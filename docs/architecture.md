# RADAR Core 아키텍처

RADAR Core는 프로젝트 프로필, 원천 자료, 분석 결과를 읽어 브라우저용 정적 카탈로그를 생성합니다. 현재 등록된 프로젝트는 **ULSAN INFORMATION RADAR**입니다. 원천과 분석은 프로젝트별 파일로 보관하고, 웹 화면은 카탈로그의 공통 형식을 사용합니다.

## 데이터 흐름

```mermaid
flowchart LR
    Board["울산시 공식 보도자료 게시판"] --> Press["울산 수집기"]
    Profile["프로젝트 프로필"] --> Press
    Profile --> Build["검증 및 집계"]
    Press --> Sources["원천 JSON"]
    Sources --> Build
    Analyses["분석 결과 JSON"] --> Build
    Build --> Dev["개발용 카탈로그"]
    Build --> Public["실제 자료만 담은 공개용 카탈로그"]
    Dev --> Local["로컬 웹 화면"]
    Public --> Pages["GitHub Pages"]
```

| 계층 | 현재 구현 | 주요 파일 |
|---|---|---|
| 수집 | 공식 게시판 첫 페이지의 응답 검증, 게시물 ID 기준 추가, 프로필의 담당부서 규칙 적용 | [울산 수집기](../projects/ulsan/press.py) · [울산 프로필](../projects/ulsan/profile.yaml) |
| 가공 | 분야·참조·시각 검증, 정렬, 상태·분포 집계 | [프로필 로더](../core/profiles.py) · [저장 모듈](../core/storage.py) · [빌드 모듈](../core/build.py) |
| 분석 | 공통 요청·결과 계약, 엔진 등록 및 상태 표시, 저장된 분석 이력 조회 | [분석 모듈](../core/analysis.py) |
| 저장 | 원천·분석을 독립 파일로 보관하고 파생 JSON을 빌드할 때 갱신 | [원천 자료](../data/ulsan/sources.json) · [분석 데이터](../data/ulsan/analyses.json) · [데이터 규격](data-schema.md) |
| 표시 | 정적 HTML과 ES 모듈이 상대 경로로 카탈로그를 읽고 검색·필터·상세와 차트 제공 | [화면 제어](../web/app.js) · [필터](../web/filters.js) · [차트](../web/charts.js) · [아이콘](../web/icons.js) |

Python은 파일 검증, 집계와 정적 빌드를 담당합니다. 브라우저는 `data/catalog.json`을 읽어 화면 안에서 검색과 필터를 처리합니다. 개발 서버는 `web/`을 로컬 HTTP로 제공하고, GitHub Pages는 공개용 출력 디렉터리를 제공합니다. 두 경로 모두 정적 파일로 작동합니다.

## 개발용 출력과 공개용 출력

| 구분 | 파일 위치 | 포함 범위 |
|---|---|---|
| 개발용 | `web/data/catalog.json` | 실제 자료와 테스트 자료, 등록된 분석 이력 |
| 공개용 | 별도 출력 경로의 `data/catalog.json` | 실제 자료 및 해당 분석 이력 |

공개 빌드는 테스트 원천과 테스트 분석을 제거한 뒤 집계하고, 정적 화면 파일과 생성된 카탈로그만 배포용 디렉터리에 넣습니다. 저장 계층은 원천과 분석의 테스트 여부가 일치해야 한다고 검증합니다. 수집 작업은 게시물 ID 기준으로 신규 원천을 추가하고, 원천과 카탈로그의 JSON은 완성된 파일을 교체하는 방식으로 기록합니다. [데이터 규격](data-schema.md) · [운영 가이드](operations.md)

## 프로젝트 프로필과 확장 지점

프로필은 JSON 호환 YAML로 읽습니다. 프로필 ID는 `projects/<id>/`의 디렉터리 이름과 일치해야 합니다. 새 프로젝트를 등록하려면 프로필과 `data/<id>/sources.json`, `data/<id>/analyses.json`을 제공하세요. 자료가 없을 때는 빈 배열로 시작할 수 있습니다.

빌드가 프로필을 디렉터리 이름순으로 읽습니다. 화면은 첫 프로젝트를 기본으로 열고, 전환하면 이전 목록 조건을 초기화합니다. 프로필에 등록된 아이콘이 없으면 격자 아이콘을 표시합니다. 울산 전용 게시판과 분류 규칙은 울산 프로필과 수집기에 있습니다. 실제 두 번째 프로젝트의 운영 상태는 [로드맵](roadmap.md)에 기록합니다.

## 분석 엔진 경계

[분석 모듈](../core/analysis.py)의 `Request`는 프로젝트 ID, 원천 ID, 입력 텍스트와 프롬프트 버전을 담습니다. `Analyzer`의 `analyze`가 공통 `Result`를 반환하는 계약을 정의합니다. 결과와 상태의 상세 필드는 [데이터 규격](data-schema.md#분석-이력)에 있습니다.

Rule-based, Manual ChatGPT, Codex, Gemini Free API, Ollama Local, ChatGPT Account가 후보로 등록되어 있으며, 모두 `not_configured`입니다. 화면의 프로젝트별 엔진 선택은 현재 페이지 세션 동안만 유지됩니다. `fixture`는 개발용 분석 예시의 출처 표시에 사용합니다.

현재 단계는 공통 계약·선택 UI·이력 조회까지 구현했습니다. 실제 호출, 인증, 자동 대체, 수동 결과 파일 교환은 후속 과제입니다. 지금은 프로젝트별 자료가 하나의 카탈로그에 들어가므로, 프로젝트 수나 자료 규모가 커지면 출력 분리와 공개 필드 선별을 검토합니다.
