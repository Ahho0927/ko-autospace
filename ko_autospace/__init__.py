"""Sentence-end Korean spacing and Plover undo integration."""

import logging
from os.path import commonprefix
import re
from weakref import WeakValueDictionary

from plover import formatting


log = logging.getLogger(__name__)

_HANGUL = re.compile(r"[가-힣]")
_SENTENCE_END = re.compile(r"""(?:[!?。！？]+|(?<!\.)\.(?![.\d]))["'”’»）)\]}]*|\r\n|[\r\n]""")
_MASK_SENTENCE_ENDS = dict.fromkeys(map(ord, ".!?。！？\r\n"), "\ufffc")
_RESET = "{:ko_spacing:reset}"
_MAX_SENTENCE_LENGTH = 2048
_LOOK_AHEAD_ACTION = getattr(formatting, "_LookAheadAction", ())
_IGNORE_ACTIONS = WeakValueDictionary()


def spacing_command(context, argument):
    if argument not in {"reset", "ignore"}:
        raise ValueError("ko_spacing expects reset or ignore")
    action = context.copy_last_action()
    if argument == "ignore":
        _IGNORE_ACTIONS[id(action)] = action
    return action


def _ignores_sentence_ends(translation):
    return any(id(action) in _IGNORE_ACTIONS for action in translation.formatting)


def _suggestions(sentence, space):
    """Map Kiwi's predictions back to the untouched string."""
    corrected = space(sentence)
    offsets = [i for i, char in enumerate(sentence) if not char.isspace()]
    if "".join(sentence[i] for i in offsets) != "".join(corrected.split()):
        return None

    offset = 0
    proposed = set()
    for char in corrected:
        if char.isspace():
            if 0 < offset < len(offsets) and offsets[offset] == offsets[offset - 1] + 1:
                proposed.add(offsets[offset])
        else:
            offset += 1
    return proposed


def _sentence_ends(text):
    for match in _SENTENCE_END.finditer(text):
        start, end = match.span()
        if text[start] == "." and start and end < len(text):
            left, right = text[start - 1], text[end]
            if left.isascii() and left.isalnum() and right.isascii() and right.isalnum():
                continue  # An internal dot in an ASCII token.
        yield end


class _Text:
    """Keep existing output and locate where a translation can own a new space."""

    def __init__(self, translations, spaces_after, inserted):
        self.owners = {}
        self.spaces = set()
        parts = []
        monitored_parts = []
        last = None
        offset = 0
        for translation in translations:
            ignore_end = _ignores_sentence_ends(translation)
            started = False
            for action in translation.formatting:
                if action.text is None:
                    continue
                leading = "" if action.prev_attach else action.space_char
                parts.append(leading)
                offset += len(leading)
                auto = id(action) in inserted
                text = action.text[1:] if auto else action.text
                if text and not started:
                    self.owners[offset] = action
                    if auto:
                        self.spaces.add(offset)
                    started = True
                parts.append(text)
                # Keep offsets aligned with the original text for spacing edits.
                monitored_parts.extend(
                    (leading, text.translate(_MASK_SENTENCE_ENDS) if ignore_end else text)
                )
                offset += len(text)
                last = action
        if spaces_after and last is not None and not last.next_attach:
            parts.append(last.space_char)
            monitored_parts.append(last.space_char)
        self.raw = "".join(parts)
        self.monitored = "".join(monitored_parts)

    def single_gap(self, offset):
        return (
            offset in self.owners and 0 < offset < len(self.raw)
            and not self.raw[offset - 1].isspace() and not self.raw[offset].isspace()
        )

    def render(self, spaces):
        parts = []
        start = 0
        for offset in sorted(spaces):
            parts.extend((self.raw[start:offset], " "))
            start = offset
        parts.append(self.raw[start:])
        return "".join(parts)

    def restored_spaces(self, old, offset):
        common = len(commonprefix((old.raw, self.raw[offset:])))
        return {
            offset + gap for gap in old.spaces
            if gap < common and self.single_gap(offset + gap)
        }


def _barrier(translation):
    return _RESET in (translation.english or "") or any(
        isinstance(action, _LOOK_AHEAD_ACTION) or action.combo or action.command or action.prev_replace
        for action in translation.formatting
    )


class Autospace:
    """Opt-in Plover extension. Leave dictionary entries and strokes intact."""

    def __init__(self, engine, space=None):
        self.engine = engine
        self._space = space
        self._inserted = WeakValueDictionary()
        self._known = WeakValueDictionary()
        self._origin = None

    def start(self):
        self._formatter = self.engine._formatter
        self._translator = self.engine._translator
        self._format = self._formatter.format
        self._translator.remove_listener(self._format)
        self._formatter.format = self.format
        self._translator.add_listener(self.format)
        self.engine.hook_connect("output_changed", self._reset)
        self.engine.hook_connect("config_changed", self._config_changed)

    def stop(self):
        self.engine.hook_disconnect("config_changed", self._config_changed)
        self.engine.hook_disconnect("output_changed", self._reset)
        self._translator.remove_listener(self.format)
        self._formatter.format = self._format
        self._translator.add_listener(self._format)
        self._reset()

    def _reset(self, *_):
        self._known.clear()
        self._origin = None

    def _config_changed(self, update):
        if "system_name" in update:
            self._reset()

    def _predict(self, text):
        try:
            if self._space is None:
                from kiwipiepy import Kiwi

                self._space = Kiwi(num_workers=1).space
            return _suggestions(text, self._space)
        except Exception:
            log.exception("ko-autospace: Kiwi spacing failed")
            return None

    def _plan(self, text, spaces, changed, complete_start):
        start = 0
        for end in _sentence_ends(text.monitored):
            if complete_start and end > changed:
                sentence = text.raw[start:end]
                if _HANGUL.search(sentence) and len(sentence) <= _MAX_SENTENCE_LENGTH:
                    predicted = self._predict(sentence)
                    if predicted is not None:
                        suggested = {start + gap for gap in predicted}
                        if start and text.raw[start - 1] not in "\r\n" and sentence[0].isalnum():
                            suggested.add(start)
                        spaces.difference_update(offset for offset in tuple(spaces) if start <= offset < end)
                        spaces.update(offset for offset in suggested if text.single_gap(offset))
            start = end
            complete_start = True

    def _apply(self, text, spaces):
        previous = text.render(text.spaces)
        replacement = text.render(spaces)
        common = len(commonprefix((previous, replacement)))
        output = self._formatter._output
        if common < len(previous):
            output.send_backspaces(len(previous) - common)
        if common < len(replacement):
            output.send_string(replacement[common:])
        for offset in text.spaces ^ spaces:
            owner = text.owners[offset]
            if offset in spaces:
                owner.text = " " + owner.text
                self._inserted[id(owner)] = owner
            else:
                owner.text = owner.text[1:]
                self._inserted.pop(id(owner), None)

    def format(self, undo, do, prev):
        if not self.engine.output:
            self._format(undo, do, prev)
            return

        previous = tuple(prev or ())
        spaces_after = self._formatter.spaces_after
        # Plover reformats restored translations. Save both their own spacing
        # and any space carried by the longer translation they replace.
        replaced = []
        if undo and do:
            for translations in (undo, do):
                if (
                    any(id(a) in self._inserted for t in translations for a in t.formatting)
                    and all(not _barrier(t) for t in translations)
                ):
                    replaced.append(_Text(translations, False, self._inserted))

        self._format(undo, do, prev)
        if not self.engine.output:
            return
        if any(_barrier(t) for t in do):
            self._reset()
            return
        if not do:
            return
        if not previous or not self._known:
            self._origin = do[0]
        for t in do:
            self._known[id(t)] = t
        has_end = any(
            any(action.text and _SENTENCE_END.search(action.text) for action in t.formatting)
            for t in do if not _ignores_sentence_ends(t)
        )
        if not has_end and not replaced:
            return
        history = previous + tuple(do)
        first = len(history) - len(do)
        while first and id(history[first - 1]) in self._known and not _barrier(history[first - 1]):
            first -= 1

        prefix = _Text(history[first:-len(do)], False, self._inserted)
        text = _Text(history[first:], spaces_after, self._inserted)
        changed = len(prefix.raw)
        spaces = text.spaces.copy()
        for old in replaced:
            spaces.update(text.restored_spaces(old, changed))
        if has_end:
            self._plan(text, spaces, changed, history[first] is self._origin)
        if spaces != text.spaces:
            self._apply(text, spaces)
