# ko-autospace

[English](README.md)

Plover가 출력한 한글을 문장 단위로 검사하고, 띄어쓰기를 수정하는 플러그인입니다. 띄어쓰기 검사는 로컬에서 Kiwi로 처리합니다.

## 설치

아래 명령어 중 하나를 실행 하고 Plover를 재기동 후, **설정 → 플러그인**으로 가서 ko-autospace 플러그인을 켭니다.

### macOS

```sh
plover_python="/Applications/Plover.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
PYTHONUSERBASE="$HOME/Library/Application Support/plover/plugins/mac" \
  "$plover_python" -m pip install --user .
```

### Windows

Plover에 포함된 Python과 버전 및 아키텍처가 같은 CPython으로 플러그인과 Kiwi 의존성의 휠을 준비합니다. 이 단계에서 소스로 배포된 Kiwi 모델도 휠로 빌드됩니다.

```sh
python -m pip wheel --no-deps --wheel-dir dist .
python -m pip wheel --wheel-dir dist "kiwipiepy>=0.19,<1"
```

Windows PowerShell에서는 `plover_console.exe`의 실제 경로를 지정합니다.

```powershell
& "C:\path\to\plover_console.exe" -s plover_plugins install --no-index --find-links ".\dist" ".\dist\ko_autospace-0.1.0-py3-none-any.whl"
```

### Linux

위와 같은 두 명령으로 휠을 만든 뒤, AppImage의 실제 경로와 파일명을 지정합니다.

```sh
"$HOME/Downloads/plover.AppImage" -s plover_plugins install --no-index --find-links ./dist ./dist/ko_autospace-0.1.0-py3-none-any.whl
```

### Python 환경에 설치한 Plover

Plover를 실행하는 Python 환경에서 `python -m pip install .`을 실행합니다.

## 동작

Plover 출력으로 마침표, 물음표, 느낌표, 줄바꿈이 감지되면 문장을 교정합니다. Plover에서 출력을 되돌리면 추가된 공백도 함께 묶여 사라집니다.

사용자가 의도적으로 입력한 기존 공백과 사전 내부 텍스트는 보존하고, 출력 사이의 빈 경계에만 공백을 추가합니다.

```
'잘못'을 하나의 스트로크로 입력한 경우 -> 잘못했다.
'못했'을 하나의 스트로크로 입력한 경우 -> 잘 못했다.
```

### 사전 명령

- `{:ko_spacing:reset}`은 추적 중인 문장을 초기화합니다. 문서나 커서 위치를 바꿨을 때 사용할 수 있습니다.
- `{:ko_spacing:ignore}`는 같은 사전 항목이 출력하는 문장부호를 문장 끝 판정에서 제외합니다. 예를 들어 소수점을 `{:ko_spacing:ignore}{^.^}`로 정의하면 `3.`에서 교정을 시작하지 않고 다음 입력을 이어서 추적합니다.

## Kiwi와 의존성 라이선스

ko-autospace는 [Kiwi](https://github.com/bab2min/kiwipiepy)를 사용합니다. 이 저장소와 플러그인 휠에는 Kiwi 코드나 모델을 포함하지 않습니다.
