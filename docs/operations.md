# 운영 가이드

## 운영 대상

| 항목 | 설정 |
|---|---|
| 공개 화면 | [울산 정보 레이더](https://aidenjack17.github.io/radar-core-pages/) |
| 배포 저장소 | [radar-core-pages](https://github.com/AidenJack17/radar-core-pages)의 기본 브랜치 `main`. 기존 `radar-core` 원격은 비공개 개발 저장소 |
| 수집 원천 | [울산광역시 공식 보도자료 게시판](https://www.ulsan.go.kr/u/rep/bbs/list.do?bbsId=BBS_0000000000000027&mId=001004003001000000)의 최신 목록 첫 페이지 |
| 워크플로 | [ulsan-press.yml](../.github/workflows/ulsan-press.yml) · [GitHub Actions 실행 목록](https://github.com/AidenJack17/radar-core-pages/actions/workflows/ulsan-press.yml) |
| 일정 | 매일 20시 17분 KST. UTC 크론 `17 11 * * *`. 같은 워크플로에서 수동 실행 가능 |
| 실행 환경 | 공개 저장소의 표준 `ubuntu-latest`, Python 3.12, GitHub Pages. 배포 아티팩트 보관 기간 1일 |

추가 지출 목표는 0원입니다. 워크플로는 공개 저장소의 기본 브랜치에서만 수집을 실행합니다. 표준 실행기와 GitHub Pages에 제공되는 무료 범위를 사용합니다. [GitHub Actions 과금 안내](https://docs.github.com/en/billing/concepts/product-billing/github-actions) · [GitHub Pages 제약](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)

예약 실행은 GitHub 상황에 따라 지연되거나 누락될 수 있습니다. 공개 저장소에 60일 동안 활동이 없으면 일정이 비활성화될 수 있습니다. 첫 페이지 밖으로 밀려난 자료를 이 수집기가 소급해서 가져오지는 않으므로, 누락이 의심되면 공식 게시판 원문과 이미 저장된 ID를 대조하세요. [GitHub 예약 실행 안내](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

## 수집과 배포 흐름

1. `collect` 작업이 최신 기본 브랜치를 체크아웃하고 울산 공식 게시판 첫 페이지를 읽습니다. 제목, 담당부서, 게시일, 상세 링크와 수집 시각을 저장합니다. ID와 분류 정책은 [데이터 규격](data-schema.md#원천-정보)에 있습니다.
2. 원천 자료와 개발용 카탈로그가 변경된 경우에만 워크플로가 그 두 파일을 커밋하고 기본 브랜치에 푸시합니다. 같은 게시물은 이전의 분류와 수집 시각을 유지합니다. 신규 0건도 정상 결과입니다.
3. 공개 빌드가 임시 경로에 정적 파일과 공개 카탈로그를 생성합니다. 공개 카탈로그의 집계는 테스트 자료·테스트 분석을 제외한 상태에서 계산합니다. 빌드한 디렉터리를 Pages 아티팩트로 올립니다.
4. `deploy` 작업이 성공한 수집 작업의 아티팩트를 GitHub Pages에 배포합니다. 두 작업은 같은 실행에서 이어지며, 같은 워크플로의 예약·수동 실행은 동시 실행 그룹으로 관리됩니다.

Pages 설정의 **Build and deployment → Source**는 **GitHub Actions**입니다. 수집 작업은 `contents: write`와 `pages: read`, 배포 작업은 `pages: write`와 `id-token: write`를 사용합니다. 배포 환경은 `github-pages`입니다. 저장소를 설정할 때 해당 권한과 환경 정책을 확인하세요. [GitHub Pages 게시 소스 설정](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) · [커스텀 배포 워크플로](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

Pages 게시물에는 공개 카탈로그가 들어갑니다. 배포 저장소의 Git 파일에는 개발용 원천과 테스트 자료가 남으므로, 공개 저장소에 동기화할 파일과 실제 자료의 출처·이용 조건을 별도로 확인하세요.

## 로컬에서 수동 수집

저장소 루트에서 실행합니다. 공식 게시판에 접속할 네트워크가 필요하며, 신규 게시물이 발견되면 로컬 `data/ulsan/sources.json`과 개발용 카탈로그가 갱신됩니다. 기본 화면에 반영하려면 실행 중인 로컬 대시보드에서 **데이터 새로고침**을 누르세요. [로컬 실행 환경](development.md)

```powershell
python radar.py collect-ulsan
```

## GitHub에서 수동 실행

1. [배포 저장소의 워크플로 화면](https://github.com/AidenJack17/radar-core-pages/actions/workflows/ulsan-press.yml)을 엽니다.
2. **Run workflow**에서 기본 브랜치 `main`을 선택합니다.
3. 실행 상세에서 `collect`과 `deploy` 두 작업의 결과를 확인합니다. 원천이 바뀌었다면 데이터 커밋이 생겼는지 확인합니다.

개발 저장소에서 바꾼 코드나 운영 문서를 게시할 때는 공개 저장소의 최신 `main`에 자동 수집 커밋이 있는지 먼저 확인하세요. 변경의 공개 범위와 승인 여부를 확인한 뒤 공개 저장소에 적용하고 이 워크플로를 실행합니다.

## 배포 검증

- `collect` 로그의 **신규**와 **중복 제외** 건수를 확인합니다. 같은 목록을 다시 읽어 신규가 없으면 변경 없는 정상 실행입니다.
- `Build public dashboard without test data`와 `Deploy dashboard` 단계가 성공했는지 확인합니다.
- [공개 대시보드](https://aidenjack17.github.io/radar-core-pages/)를 새로고침해 실제 보도자료만 표시되는지 확인합니다. [공개 카탈로그](https://aidenjack17.github.io/radar-core-pages/data/catalog.json)의 `sources`와 `analyses`에 테스트 항목이 없고, 목록과 분야별 집계가 맞는지 확인합니다. ‘미분류’ 필터에서도 해당 자료를 열 수 있어야 합니다.
- 검증한 실행 링크와 결과는 [검증 기록](test-results.md)에 남깁니다. 예약 실행의 지속 여부는 Actions 실행 목록의 이벤트 유형으로 확인합니다.

## 장애 대응

| 증상 | 확인 및 대응 |
|---|---|
| 예약 실행이 없거나 작업이 건너뛰어짐 | 공개 배포 저장소, 기본 브랜치의 워크플로 경로, 예약 활성화 상태를 확인합니다. 예약 지연이나 비활성화가 원인이면 활성 상태를 확인한 뒤 `main`에서 수동 실행합니다. |
| 접속 오류, 타임아웃, 게시판 열이나 상세 링크 구조 오류 | 공식 게시판이 열리는지와 로그의 오류 위치를 확인합니다. 파싱 오류라면 게시판 응답과 [수집기](../projects/ulsan/press.py)가 기대하는 열, 날짜, 링크 형식을 대조합니다. 접속 또는 파싱 단계에서 실패하면 원천 파일 쓰기 전에 종료합니다. |
| 수집 잠금 오류 | 다른 수집이 끝날 때까지 기다립니다. 강제 종료의 잔여 잠금이라면 실행 중인 수집기가 없는 것을 확인하고 `data/ulsan/.press-collection.lock`을 지운 뒤 다시 시도합니다. |
| 데이터 검증 또는 공개 빌드 실패 | 로그에 나온 원천 ID, 분야 설정, 분석 참조, 출력 경로를 확인합니다. 수집 후 빌드가 실패했다면 로컬 원천 파일에 신규 자료가 이미 저장됐을 수 있으므로 원천과 카탈로그를 개별 확인합니다. [데이터 규격](data-schema.md) · [공개 빌드 미리보기](development.md#공개-빌드-미리보기) |
| 데이터 푸시 실패 | Actions 토큰의 쓰기 권한, 브랜치 보호 또는 실행 중 추가된 커밋을 확인합니다. 최신 `main`을 기준으로 다시 실행합니다. |
| 수집 성공, Pages 배포 실패 | Pages의 게시 소스, `github-pages` 환경과 아티팩트 업로드를 확인합니다. 배포 전 단계에서 실패했다면 마지막으로 성공한 게시물이 계속 제공됩니다. 설정을 바로잡고 최신 기본 브랜치에서 수동 실행하면 새 아티팩트로 올라갑니다. |
| 배포 성공 직후 예전 화면이 보임 | Pages 주소와 카탈로그 주소를 각각 확인한 뒤 브라우저를 새로고침합니다. 직전 실행과 최신 실행의 배포 상태 및 카탈로그 내용을 대조합니다. |
