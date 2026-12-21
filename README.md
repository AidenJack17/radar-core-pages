# RADAR Core

여러 분야의 정보를 같은 형식으로 탐색하는 정적 대시보드입니다. 첫 프로필은 **ULSAN INFORMATION RADAR**입니다.

> 울산시 공식 보도자료와 테스트 자료 52건을 함께 표시합니다. 공식 자료는 제목과 게시 정보로 탐색할 수 있고, 상세 화면에서 원문을 열 수 있습니다. 목록의 ‘테스트’ 표시가 붙은 자료와 해당 분석 결과는 가상 예시입니다.

## 로컬 실행

Python 3.11 이상과 최신 브라우저가 필요합니다. Python 표준 라이브러리만 사용합니다. 프로젝트 루트에서 실행하세요.

```powershell
python radar.py serve
```

[대시보드 열기](http://127.0.0.1:8765/) · 종료는 실행한 터미널에서 Ctrl+C입니다. 서버는 이 PC의 127.0.0.1에서만 요청을 받습니다. 포트가 사용 중이면 `python radar.py serve --port 8766`으로 실행하고 주소의 포트도 변경하세요.

Windows에서 기본 python 명령이 실행되지 않으면 이 PC에서 확인한 다음 명령을 사용할 수 있습니다.

```powershell
& "$HOME\AppData\Local\Python\pythoncore-3.14-64\python.exe" -X utf8 radar.py serve
```

## 사용 방법

- 상단의 프로젝트 이름을 누르면 등록된 프로필이 표시됩니다. 현재는 울산 한 개입니다.
- 분야 메뉴나 분포 차트 아래 범례를 선택하면 목록이 좁혀집니다. 좁은 화면에서는 왼쪽 위 버튼으로 메뉴를 여세요.
- 제목·원천 내용·정보원·담당부서 검색과 상태 필터를 함께 쓸 수 있습니다. 자료를 누르면 식별자, 세 종류의 날짜, 담당부서(등록된 경우), 확보 범위, 원문 링크와 분석 이력을 볼 수 있습니다.
- 상단 수치와 분야별 분포는 프로젝트 전체 기준입니다. 목록 건수만 필터에 따라 달라집니다. N은 최신 수집 시각 기준 24시간 이내의 자료입니다.
- 왼쪽 아래 AI 엔진 설정에서 후보를 선택합니다. 선택은 즉시 적용되며 탭을 닫거나 페이지를 새로고침하면 사라집니다. 모든 후보는 미연결이고 자동 대체와 유료 호출은 없습니다.

## 수정과 빌드

| 수정 대상 | 파일 |
|---|---|
| 프로젝트 이름, 분야, 아이콘, 색상, 신규 시간 | [profile.yaml](projects/ulsan/profile.yaml) |
| 원천 자료와 분석 예시 | [sources.json](data/ulsan/sources.json), [analyses.json](data/ulsan/analyses.json) |
| 분석 계약과 후보 엔진 | [analysis.py](core/analysis.py) |
| 표시 및 상호작용 | [web/](web/) |

프로필은 YAML 1.2 중 JSON과 호환되는 문법을 사용합니다. 큰따옴표와 중괄호를 유지하고 주석을 넣지 마세요.

```powershell
python radar.py build
```

서버 시작 시에도 자동으로 빌드합니다. 서버 실행 중 원본을 수정했다면 다른 터미널에서 빌드 후 대시보드 오른쪽 위 새로고침을 누르세요. 이 버튼은 생성된 JSON을 다시 읽고 목록 조건을 초기화합니다. 원천 자료를 수집하지 않습니다.

`web/data/catalog.json`은 로컬 개발용 빌드 출력이며 테스트 자료를 포함합니다. ES 모듈과 JSON 요청을 사용하므로 HTML 파일을 더블클릭하면 정상 동작하지 않습니다. 공개 사이트 파일을 로컬에서 확인할 때는 `python radar.py build --public-dir <새 경로>`로 별도 디렉터리를 생성하세요. **공개 카탈로그에는 실제 원천 자료와 해당 분석 이력이 포함되므로 추가할 자료의 공개 범위를 먼저 확인하세요.**

## 울산시 보도자료 수집

프로젝트 루트에서 실행하세요. Python 표준 라이브러리로 [울산시 공식 보도자료 게시판](https://www.ulsan.go.kr/u/rep/bbs/list.do?bbsId=BBS_0000000000000027&mId=001004003001000000)의 첫 페이지를 읽고 대시보드 데이터를 갱신합니다. 실행할 때 인터넷 연결이 필요합니다.

```powershell
python radar.py collect-ulsan
```

게시판 최신 목록의 각 제목, 담당부서, 게시일, 상세 링크를 저장합니다. 같은 게시물 ID가 있으면 기존 분류와 수집 시각을 유지합니다. `profile.yaml`의 `press_board.department_categories`에 명시된 담당부서만 자동으로 분류하고, 나머지는 ‘미분류’에 표시합니다. 서버를 실행 중이면 대시보드의 데이터 새로고침 버튼을 누르세요.

목록이 비거나 필수 열을 읽을 수 없으면 오류를 표시하고 입력 파일을 유지합니다. 수집 프로세스가 강제 종료되어 잠금이 남았다면, 실행 중인 수집기가 없는 것을 확인한 뒤 `data/ulsan/.press-collection.lock`을 지우고 다시 실행하세요.

### GitHub Actions 자동 수집

[자동 수집 워크플로](.github/workflows/ulsan-press.yml)는 기본 브랜치에서 매일 한국시간 20시 17분에 실행됩니다. GitHub의 Actions 화면에서 **Ulsan press releases and dashboard → Run workflow**로 바로 실행할 수도 있습니다.

공개 저장소의 표준 Ubuntu 실행기를 사용합니다. Pages의 게시 소스를 **GitHub Actions**로 설정하면, 수집과 빌드가 성공한 실행에서 공개용 사이트를 배포합니다. 공개 카탈로그는 테스트 자료와 테스트 분석을 제외한 뒤 목록·신규·분야별 분포·분석 완료 건수를 계산합니다. 개발용 자료는 저장소에 보존되며, 원천 자료와 개발 카탈로그가 달라진 경우에만 해당 두 파일을 커밋합니다. 게시판 첫 페이지 밖으로 넘어간 자료는 다음 실행에서 가져오지 못할 수 있습니다.

GitHub의 예약 실행은 지연될 수 있으며, 공개 저장소에 60일 동안 활동이 없으면 일정이 비활성화될 수 있습니다. 실패한 실행은 Actions 로그에서 확인하고 필요할 때 수동으로 다시 실행하세요. [예약 실행 제한](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

## 테스트

루트에서 순서대로 실행하세요. Node.js는 필터 단위 테스트에만 사용합니다. 별도 패키지 설치는 없습니다.

```powershell
python radar.py build
python -m unittest discover -s tests -v
node --test tests/filters.test.mjs
```

테스트는 울산 샘플과 보도자료 수집기의 중복, 목록 구조 오류, 미분류 처리도 확인합니다. 수집기 자동 테스트는 로컬 HTML 예시를 사용합니다.

[시스템 구조](docs/architecture.md) · [데이터 규격](docs/data-schema.md) · [로드맵](docs/roadmap.md) · [검증 기록](docs/test-results.md) · [변경 이력](CHANGELOG.md)
