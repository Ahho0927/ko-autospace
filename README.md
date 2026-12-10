# ko-autospace

Plover가 출력한 한글에 문장 단위로 띄어쓰기를 추가하는 플러그인입니다. 현재 속기 시스템과 사전을 그대로 사용하며, 띄어쓰기는 로컬에서 Kiwi로 처리합니다.

## 설치

macOS에서는 Plover를 종료한 뒤 이 저장소의 루트에서 다음 명령을 실행합니다.

```sh
plover_python="/Applications/Plover.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
PYTHONUSERBASE="$HOME/Library/Application Support/plover/plugins/mac" \
  "$plover_python" -m pip install --user .
```

다른 운영체제에서 Python 환경으로 Plover를 실행 중이라면 같은 환경에서 `python -m pip install .`을 실행합니다. Plover를 다시 열고 **Configure → Plugins → ko-autospace**를 켭니다.

Plover 5.4.1에서 검증했습니다. 자동 띄어쓰기에는 Plover가 직접 출력하는 완성된 한글이 필요합니다. 운영체제 IME 안에서 조합되는 텍스트는 플러그인이 읽을 수 없습니다.

## 동작

마침표, 물음표, 느낌표 또는 줄바꿈에서 문장을 교정합니다. 기존 공백과 사전 번역 내부의 텍스트는 보존하고, 번역 사이의 빈 경계에만 공백을 추가합니다. Plover에서 번역을 되돌리면 그 앞에 추가된 공백도 함께 사라집니다.

### 사전 명령

- `{:ko_spacing:reset}`은 추적 중인 문장을 초기화합니다. 문서나 커서 위치를 바꿨을 때 사용할 수 있습니다.
- `{:ko_spacing:ignore}`는 같은 사전 항목이 출력하는 문장부호를 문장 끝 판정에서 제외합니다. 예를 들어 소수점을 `{:ko_spacing:ignore}{^.^}`로 정의하면 `3.`에서 교정을 시작하지 않고 다음 입력을 이어서 추적합니다.
