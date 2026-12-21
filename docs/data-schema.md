# RADAR Core 데이터 규격

파일은 UTF-8로 저장합니다. ID는 프로젝트 내부에서 자료 종류별로 유일한 비어 있지 않은 문자열입니다. 다른 프로젝트를 함께 참조할 때는 프로젝트 ID를 같이 사용합니다.

## 프로젝트 프로필

`projects/<id>/profile.yaml`은 JSON 호환 YAML 1.2 객체입니다. 현재 로더는 일반 들여쓰기식 YAML, 주석, 앵커를 지원하지 않습니다.

| 필드 | 형식 및 의미 |
|---|---|
| id | 소문자 영문·숫자·밑줄·하이픈으로 된 폴더 이름 |
| name / display_name | 상단 프로젝트 이름 / 선택 창과 탭 제목 |
| new_hours | 신규 판정 구간의 시간 수, 양의 정수 |
| categories | 1개 이상의 분야 배열. 각 항목에 id, name, color(6자리 HEX), 선택적 icon 키 사용 |
| press_board | 울산 프로필의 게시판 설정. `name`은 정보원 표시 이름, `list_url`은 목록 주소, `department_categories`는 담당부서와 분야 ID의 대응 |

## 원천 정보

`data/<id>/sources.json`의 각 배열 원소에 아래 필드를 둡니다.

| 필드 | 형식 및 의미 |
|---|---|
| id / is_test | 원천 ID / 가상 자료 여부를 나타내는 불리언 |
| title / source | 제목 / 정보원 표시 이름 |
| department | 담당부서 명칭. 선택 사항이며 미확인 시 키를 생략하거나 null |
| content | 해당 확보 범위에서 얻은 텍스트. 내용 미확보 시 빈 문자열 |
| coverage | full 전체 본문, partial 일부 본문, summary 요약, title 제목, metadata 메타데이터 |
| category | 프로필에 등록된 분야 ID 한 개 |
| published_on / event_on | 게시·발표일 / 사건 발생일. 각각 YYYY-MM-DD 또는 미상일 때 null |
| collected_at | 수집 시각. 시간대가 포함된 ISO 8601 문자열 |
| url | HTTP(S) 원문 주소. 미확보 시 null |

미상인 발생일을 발표일로 채우지 않습니다. 가상 예시의 URL은 null입니다. 실제 보도자료는 울산시 공식 게시판의 제목·담당부서·작성일자와 상세 페이지 주소를 저장합니다. 자료 ID는 `ulsan-press-` 뒤에 원본 게시물의 `dataId`를 붙입니다. 수집기는 기존 ID를 건너뛰고, 담당부서에 대응하는 분야가 없으면 `unclassified`에 저장합니다. 울산 프로필에는 이 항목이 ‘미분류’로 등록되어 있습니다. 프로필에 없는 분류는 빌드 오류로 처리합니다.

## 분석 이력

`data/<id>/analyses.json`은 별도 배열입니다. 재분석하면 새로운 결과 ID로 추가합니다. 같은 원천에 결과가 여러 개 있을 수 있습니다.

| 필드 | 형식 및 의미 |
|---|---|
| id / source_id | 분석 결과 ID / 같은 프로젝트의 원천 ID |
| is_test | 원천의 테스트 여부와 같아야 하는 불리언 |
| engine_id / model / prompt_version | 엔진, 모델, 프롬프트 버전 식별자 |
| created_at | 시간대가 포함된 결과 생성 시각. 수집 시각 이후 또는 같은 시각 |
| status | not_configured, ready, running, waiting_for_result, completed, failed 중 하나 |
| summary | 결과 요약. completed일 때 비어 있지 않은 문자열 필수. 그 외에는 null 허용 |

예시 식별자는 fixture / sample / demo-v1입니다. 실제 모델 호출 이력이 없습니다.

## 표시용 카탈로그와 집계

일반 빌드는 개발용 카탈로그에 가상 자료를 포함합니다. 공개 빌드에서는 `is_test: true`인 원천과 분석을 먼저 제외하고 아래 집계를 다시 계산합니다. 출력은 별도 디렉터리에 생성되며 원천 파일과 개발용 카탈로그는 보존합니다.

개발용 `web/data/catalog.json`과 공개 출력 경로 아래의 `data/catalog.json`은 같은 형식을 사용합니다. 카탈로그의 `engines`는 엔진 ID·이름·상태를 담고, 각 `projects` 항목은 `profile`, `sources`, `analyses`, `as_of`, `counts`, `metrics`로 구성됩니다. 원천 사본에만 `is_new`와 `analyzed`를 추가합니다. 원천은 수집 시각, 결과는 분석 생성 시각 내림차순으로 정렬합니다.

- 기준 시각 T는 가장 늦은 수집 시각입니다. 자료가 비면 T는 null이며 지표는 모두 0입니다.
- 신규는 **T − new_hours < 수집 시각 ≤ T**로 계산합니다. 현재 PC 시계에 따라 가상 자료가 오래되어도 테스트 결과는 같습니다.
- 분석 완료는 completed 결과가 하나 이상 있는 원천의 수입니다. 이후 재시도가 실패해도 이전 완료 기록이 유지됩니다.
- counts는 분야별 건수입니다. 표시 비율은 전체 원천 수를 분모로 소수점 첫째 자리까지 반올림합니다.
- metrics의 total, new, analyzed는 각각 [건수, 시간 구간별 건수 배열]입니다. 추이선은 T에서 역산한 12개 구간을 오래된 순으로 표시합니다. 전체와 완료는 24시간씩, 신규는 new_hours의 1/12씩입니다. 완료 추이의 기준도 원천 수집 시각입니다. 12일보다 오래된 자료는 전체 수치에는 포함되지만 추이선에서는 빠집니다.
