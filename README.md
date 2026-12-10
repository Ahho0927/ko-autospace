# ko-autospace

[한국어](README.ko.md)

ko-autospace is a Plover plugin that corrects spacing in Hangul output one sentence at a time. It uses Kiwi to process text locally.

## Installation

Run the commands for your platform from the repository root, restart Plover, and enable **ko-autospace** under **Configure → Plugins**.

### macOS

```sh
plover_python="/Applications/Plover.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
PYTHONUSERBASE="$HOME/Library/Application Support/plover/plugins/mac" \
  "$plover_python" -m pip install --user .
```

### Windows

Use a CPython installation that matches the version and architecture of Plover's bundled Python to build wheels for the plugin and its Kiwi dependencies. This also builds a wheel for the Kiwi model when it is distributed as source.

```sh
python -m pip wheel --no-deps --wheel-dir dist .
python -m pip wheel --wheel-dir dist "kiwipiepy>=0.19,<1"
```

In PowerShell, substitute the actual path to `plover_console.exe`.

```powershell
& "C:\path\to\plover_console.exe" -s plover_plugins install --no-index --find-links ".\dist" ".\dist\ko_autospace-0.1.0-py3-none-any.whl"
```

### Linux

Build the wheels using the same two commands shown above. Substitute the actual path and filename of your Plover AppImage.

```sh
"$HOME/Downloads/plover.AppImage" -s plover_plugins install --no-index --find-links ./dist ./dist/ko_autospace-0.1.0-py3-none-any.whl
```

### Plover installed in a Python environment

Run `python -m pip install .` in the same Python environment that runs Plover.

## How it works

The plugin corrects spacing when Plover outputs a period, question mark, exclamation point, or line break. Undoing a translation in Plover also removes the space added before it.

The plugin preserves existing spaces and the text inside dictionary translations. It only adds spaces at unspaced boundaries between translations.

```
Entering '잘못' in one stroke -> 잘못했다.
Entering '못했' in one stroke -> 잘 못했다.
```

### Dictionary commands

- `{:ko_spacing:reset}` clears the sentence being tracked. Use it after switching documents or moving the cursor.
- `{:ko_spacing:ignore}` excludes punctuation emitted by the same dictionary entry from sentence-end detection. For example, define the decimal point as `{:ko_spacing:ignore}{^.^}` to keep tracking input after `3.` without triggering correction.

## Kiwi and dependency licensing

ko-autospace uses [Kiwi](https://github.com/bab2min/kiwipiepy). Kiwi's code and models are installed as separate dependencies.
