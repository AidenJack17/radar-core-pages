# RADAR Core

여러 분야의 정보를 같은 형식으로 탐색하는 정적 대시보드입니다. 첫 프로필은 **ULSAN INFORMATION RADAR**입니다.

> **Task 001 테스트 환경**  
> 제목, 정보원, 날짜, 본문, 분석 결과는 화면과 집계 검증을 위해 작성한 가상 예시입니다. 실제 울산시 발표나 언론 보도로 인용하지 마세요. 수집기와 AI 서비스는 연결되어 있지 않습니다.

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
- 제목·원천 내용·정보원 검색과 상태 필터를 함께 쓸 수 있습니다. 자료를 누르면 식별자, 세 종류의 날짜, 확보 범위, 원천 내용과 분석 이력이 열립니다.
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

`web/data/catalog.json`은 빌드할 때 교체되는 출력입니다. 직접 수정하지 마세요. ES 모듈과 JSON 요청을 사용하므로 HTML 파일을 더블클릭하면 정상 동작하지 않습니다. 정적 호스팅 시에는 빌드 후 `web/`의 내용 전체를 같은 상대 경로로 제공하세요. **카탈로그에는 원천 자료와 분석 이력이 포함되므로 공개 전 전체 내용을 검토해야 합니다.** 이번 단계에서 외부 배포는 하지 않았습니다.

## 테스트

루트에서 순서대로 실행하세요. Node.js는 필터 단위 테스트에만 사용합니다. 별도 패키지 설치는 없습니다.

```powershell
python radar.py build
python -m unittest discover -s tests -v
node --test tests/filters.test.mjs
```

테스트는 현재 울산 샘플을 기준으로 합니다. 자료를 바꾸면 샘플 건수와 검색어의 기대값도 함께 점검하세요.

[시스템 구조](docs/architecture.md) · [데이터 규격](docs/data-schema.md) · [로드맵](docs/roadmap.md) · [검증 기록](docs/test-results.md) · [변경 이력](CHANGELOG.md)
