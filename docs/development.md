# 개발 가이드

## 실행 환경

로컬 대시보드에는 Python 3.11 이상과 ES 모듈을 지원하는 최신 브라우저가 필요합니다. Python 코드는 표준 라이브러리만 사용합니다. Node.js는 JavaScript 테스트와 구문 검사에만 사용하며 패키지 설치 없이 실행할 수 있습니다. GitHub Actions의 실행 환경은 [운영 가이드](operations.md)에 기록합니다.

명령은 저장소 루트에서 실행합니다. 이 문서의 셸 예시는 PowerShell입니다.

```powershell
python --version
node --version
```

Windows에서 `python` 명령을 찾을 수 없거나 Microsoft Store 별칭으로 열리면 설치된 실행 파일을 직접 사용하세요. 아래 경로는 이 작업 환경에서 확인한 Python 3.14 실행 파일입니다. 다른 PC에서는 자신의 설치 경로를 사용하세요.

```powershell
& "$HOME\AppData\Local\Python\pythoncore-3.14-64\python.exe" -X utf8 radar.py serve
```

## 로컬 대시보드

```powershell
python radar.py serve
```

서버는 시작할 때 개발용 카탈로그를 빌드하고 이 PC의 [127.0.0.1:8765](http://127.0.0.1:8765/)에서 `web/`을 제공합니다. 종료는 Ctrl+C입니다. 포트 충돌이 있으면 아래 명령으로 실행한 뒤 [127.0.0.1:8766](http://127.0.0.1:8766/)을 여세요.

```powershell
python radar.py serve --port 8766
```

서버를 켠 채 프로필이나 자료를 수정했다면 다른 터미널에서 다시 빌드하고 대시보드의 **데이터 새로고침**을 누르세요. 이 버튼은 카탈로그를 다시 읽고 목록 조건을 초기화합니다. 수집을 실행하려면 [운영 가이드의 수동 수집 절차](operations.md#로컬에서-수동-수집)를 사용하세요. 브라우저는 ES 모듈과 JSON을 HTTP로 읽으므로 HTML 파일은 서버를 통해 엽니다.

```powershell
python radar.py build
```

## 공개 빌드 미리보기

아래 명령은 기존에 없는 임시 경로에 공개 파일을 생성합니다. 이 경로는 개발용 `web/` 밖에 있어야 합니다. 실행 후 [127.0.0.1:8766](http://127.0.0.1:8766/)을 열고, 확인을 마치면 Ctrl+C로 서버를 종료하세요.

```powershell
$radarPublicDir = Join-Path $env:TEMP ("radar-public-" + [guid]::NewGuid().ToString("N"))
python radar.py build --public-dir $radarPublicDir
python -m http.server 8766 --bind 127.0.0.1 --directory $radarPublicDir
```

개발용 카탈로그는 `web/data/catalog.json`, 공개용 카탈로그는 출력 경로 아래의 `data/catalog.json`입니다. 두 파일 모두 빌드 출력입니다. 변경은 원천 자료, 분석 데이터 또는 프로젝트 설정에 적용하세요.

## 수정 위치

| 수정 대상 | 위치 |
|---|---|
| 울산 프로젝트 이름, 분야·아이콘·색상, 신규 시간, 수집·분류 규칙 | [울산 프로필](../projects/ulsan/profile.yaml) |
| 공식·테스트 원천, 분석 예시 | [원천 자료](../data/ulsan/sources.json) · [분석 데이터](../data/ulsan/analyses.json) |
| 입력 필드와 집계 기준 | [데이터 규격](data-schema.md) |
| 표시 및 상호작용 | [웹 디렉터리](../web/) |
| 분석 계약과 엔진 등록 | [분석 모듈](../core/analysis.py) |
| 단위·통합 테스트 | [테스트 디렉터리](../tests/) |

프로필 파일은 JSON 호환 YAML입니다. 수정할 때 큰따옴표, 중괄호, 배열 표기를 유지하세요.

## 자동 테스트

루트에서 순서대로 실행하세요. JavaScript 테스트는 개발용 카탈로그를 읽으므로 먼저 빌드합니다.

```powershell
python radar.py build
python -m unittest discover -s tests -v
node --test tests/filters.test.mjs
```

웹 JavaScript 구문을 별도로 확인하려면 다음 명령을 실행하세요.

```powershell
Get-ChildItem -Path web -Filter *.js -File | ForEach-Object { node --check $_.FullName }
```

Python 테스트는 프로필·자료 검증, 집계, 공개 빌드 분리, 수집 시 중복·미분류·잘못된 응답을 확인합니다. 수집기 테스트는 로컬 HTML과 임시 디렉터리를 사용합니다. JavaScript 테스트는 분야·검색어·상태의 조합과 정렬을 확인합니다. 테스트 예시 데이터를 의도적으로 변경했으면 관련 기대값과 함께 검토하세요. 현행 결과와 이전 실행은 [검증 기록](test-results.md)에 있습니다.

브라우저로 확인할 때는 개발 화면의 테스트 표식과 공개 미리보기의 실제 자료 집계를 비교하세요. 검색, 분야 필터, 상세 화면과 원문 링크가 보이는지 확인하면 빌드부터 표시까지 점검할 수 있습니다. 배포된 사이트 검증 절차는 [운영 가이드](operations.md#배포-검증)에 있습니다.
