# ko-autospace

Plover가 출력한 한글에 문장 단위로 띄어쓰기를 추가하는 플러그인입니다. 현재 속기 시스템과 사전을 그대로 사용하며, 띄어쓰기는 로컬에서 Kiwi로 처리합니다.

## 설치

Plover를 종료한 뒤 이 저장소를 내려받은 폴더에서 운영체제에 맞는 명령을 실행합니다. 설치 후 Plover를 다시 열고 **Configure → Plugins → ko-autospace**를 켭니다.

### macOS

```sh
plover_python="/Applications/Plover.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
PYTHONUSERBASE="$HOME/Library/Application Support/plover/plugins/mac" \
  "$plover_python" -m pip install --user .
```

### Windows 설치판과 Linux AppImage

Plover에 포함된 Python과 버전 및 아키텍처가 같은 CPython으로 플러그인과 Kiwi 의존성의 휠을 준비합니다. 이 단계에서 소스로 배포된 Kiwi 모델도 휠로 빌드됩니다.

```sh
python -m pip wheel --no-deps --wheel-dir dist .
python -m pip wheel --wheel-dir dist "kiwipiepy>=0.19,<1"
```

**Windows PowerShell**에서는 `plover_console.exe`의 실제 경로를 지정합니다.

```powershell
& "C:\path\to\plover_console.exe" -s plover_plugins install --no-index --find-links ".\dist" ".\dist\ko_autospace-0.1.0-py3-none-any.whl"
```

**Linux**에서는 AppImage의 실제 경로와 파일명을 지정합니다.

```sh
"$HOME/Downloads/plover.AppImage" -s plover_plugins install --no-index --find-links ./dist ./dist/ko_autospace-0.1.0-py3-none-any.whl
```

Plover 실행 파일과 플랫폼별 경로는 [Plover 명령줄 문서](https://plover.readthedocs.io/en/v5.4.1/cli_reference.html)에서 확인할 수 있습니다.

### Python 환경에 설치한 Plover

Plover를 실행하는 Python 환경에서 `python -m pip install .`을 실행합니다.

Plover 5.4.1에서 검증했습니다. 자동 띄어쓰기에는 Plover가 직접 출력하는 완성된 한글이 필요합니다. 운영체제 IME 안에서 조합되는 텍스트는 플러그인이 읽을 수 없습니다.

## 동작

마침표, 물음표, 느낌표 또는 줄바꿈에서 문장을 교정합니다. 기존 공백과 사전 번역 내부의 텍스트는 보존하고, 번역 사이의 빈 경계에만 공백을 추가합니다. Plover에서 번역을 되돌리면 그 앞에 추가된 공백도 함께 사라집니다.

### 사전 명령

- `{:ko_spacing:reset}`은 추적 중인 문장을 초기화합니다. 문서나 커서 위치를 바꿨을 때 사용할 수 있습니다.
- `{:ko_spacing:ignore}`는 같은 사전 항목이 출력하는 문장부호를 문장 끝 판정에서 제외합니다. 예를 들어 소수점을 `{:ko_spacing:ignore}{^.^}`로 정의하면 `3.`에서 교정을 시작하지 않고 다음 입력을 이어서 추적합니다.

## Kiwi와 의존성 라이선스

자동 띄어쓰기에는 Minchul Lee(bab2min)와 기여자들의 [Kiwi](https://github.com/bab2min/kiwipiepy)를 사용합니다. `kiwipiepy`와 모델은 pip가 별도로 설치합니다. 이 저장소와 플러그인 휠에는 Kiwi 코드나 모델을 포함하지 않습니다.

검증한 [kiwipiepy 0.25.1](https://pypi.org/project/kiwipiepy/0.25.1/)과 [kiwipiepy-model 0.25.0](https://pypi.org/project/kiwipiepy-model/0.25.0/)은 Apache-2.0입니다. 구버전은 조건이 다를 수 있습니다. 패키지를 묶어 재배포할 때는 포함하는 버전의 라이선스와 고지 조건을 확인하세요. [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0)
