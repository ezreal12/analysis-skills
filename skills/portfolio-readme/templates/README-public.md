<!--
작성 메모 (저장 전에 이 주석 블록을 지운다)
- 규칙은 references/writing-guide.md. 제목은 읽는 사람이 답을 얻는 문구로 쓴다. "내가 한 일", "개요", "주요 기능", "결론"은 쓰지 않는다.
- 굵은 라벨 불릿(- **라벨**: 설명)은 README 전체에서 5개 이하. 병렬 데이터는 표로, 이유와 인과는 문장으로.
- 숫자는 facts-ledger.md의 값만 쓴다. 근거는 blob 링크(분석한 커밋에 고정)로 한 번의 클릭 거리에 둔다.
- 기존 README의 실행·설정·사용법은 문장 그대로 run 섹션으로 옮긴다. 기존 글이 코드와 어긋나 보여도 고치지 말고 보고서에만 적는다.
-->
<!-- portfolio-readme:begin header -->
# {{프로젝트 이름 — 기존 README의 제목을 유지하되, 제목이 이름뿐이면 바로 아래 한 문장에 가치를 쓴다}}

{{첫 문단 (3~5문장): 누구의 어떤 문제를 어떤 방법으로 푸는 프로젝트인지, 무엇이 어려웠는지를 제약 값과 함께}}

| 질문 | 답 |
|---|---|
| 무엇을 했나 | {{한 문장}} |
| 왜 어려웠나 | {{제약을 값으로}} |
| 범위 | {{개인/팀. 팀이면 본인 담당 구성 요소와 커밋 비중은 한 곳에서만}} |
| 확인 방법 | {{테스트, 실제 사용, 비교 대상. 구현 때문에 당연한 일치는 쓰지 않는다}} |

{{기존 README의 배지·스크린샷이 있으면 여기에 그대로. 없으면 이 줄 삭제}}
<!-- portfolio-readme:end header -->

<!-- portfolio-readme:begin video -->
<!-- portfolio-readme:end video -->

<!-- portfolio-readme:begin maps -->
## 더 깊이 보려면

README에 다 담지 못한 세부를 두 개의 인터랙티브 마크맵으로 펼쳤습니다. 노드를 클릭하면 접고 펼 수 있고, `/` 키로 검색됩니다. 노드마다 코드 근거 링크가 붙어 있습니다.

| 마크맵 | 답하려는 질문 |
|---|---|
| [{{과정 지도의 이름 — 질문형. 독자 역할을 쓰지 않는다}}]({{Pages URL}}markmap/process.html) | {{무엇을 어떻게 만들었고 무엇을 근거로 어디까지 확인했는가}} |
| [{{구조 지도의 이름}}]({{Pages URL}}markmap/structure.html) | {{코드베이스가 어떻게 짜여 있고, 처음 일하려면 어디서 무엇을 보는가}} |
<!-- portfolio-readme:end maps -->

<!-- portfolio-readme:begin overview -->
## {{해결하는 문제를 말하는 제목}}

{{문제와 대상 (2~4문장).}}

### 지금 어디까지 되는가

| 기능 또는 구간 | 상태 | 근거 |
|---|---|---|
| {{기능}} | {{동작/일부/미구현. 확인한 방법}} | [`{{경로}}`]({{blob 링크}}) |
<!-- portfolio-readme:end overview -->

<!-- portfolio-readme:begin role -->
## 만든 것과 가져다 쓴 것

| 만든 것 | 가져다 쓴 것 |
|---|---|
| {{산출물 이름: 한 구절}} | {{라이브러리, 서비스, 원본 자료}} |
<!-- portfolio-readme:end role -->

<!-- portfolio-readme:begin architecture -->
## {{구조를 말하는 제목}}

| 구성 요소 | 하는 일 | 위치 |
|---|---|---|
| {{역할 이름}} | {{입력 → 출력}} | [`{{경로}}`]({{blob 링크}}) |

### {{핵심 흐름 한 건을 따라가기}}

1. {{단계}} ([`{{파일}}:{{줄}}`]({{blob 링크}}#L{{시작}}-L{{끝}}))
2. {{단계}}
<!-- portfolio-readme:end architecture -->

<!-- portfolio-readme:begin tech -->
## 결정과 대안

{{결정 3개 안팎. 각각 한 문단: 채택안, 검토한 대안, 버린 이유, 감수한 단점. 근거 커밋이나 이슈가 있으면 링크}}
<!-- portfolio-readme:end tech -->

<!-- portfolio-readme:begin troubleshooting -->
## 막혔던 일

{{커밋·이슈·로그에서 확인되는 사례 1~3건. 가설, 관측한 값, 원인, 수정, 재확인을 문단으로. 근거 [커밋]({{commit 링크}})}}
<!-- portfolio-readme:end troubleshooting -->

<!-- portfolio-readme:begin impact -->
<!-- portfolio-readme:end impact -->

<!-- portfolio-readme:begin quality -->
## 테스트와 운영

{{테스트 함수 수와 이번에 다시 돌린 결과(날짜, 환경, 통과/실패/오류/건너뜀, 실패 원인). CI가 자동으로 하는 일, 배포 방식, 로깅. 개수는 무엇을 보증하는지와 함께}}
<!-- portfolio-readme:end quality -->

<!-- portfolio-readme:begin retrospective -->
## 아직 안 되는 것과 한계

{{코드의 TODO·FIXME, 열린 이슈, 문서에 적힌 제약 중 기능·구조에 관한 것. 첫 문장부터 구체 사실. 근거 링크}}
<!-- portfolio-readme:end retrospective -->

<!-- portfolio-readme:begin background -->
## 용어

| 용어 | 이 프로젝트에서의 뜻 |
|---|---|
| {{README에서 쓰는데 설명 없이는 막히는 말}} | {{뜻}} |
<!-- portfolio-readme:end background -->

<!-- portfolio-readme:begin run -->
## 실행 방법

{{기존 README의 설치·실행·설정·사용법을 문장 그대로 옮긴다. 기존 제목은 ### 로 한 단계 내린다. 기존 README에 없으면 코드(패키지 스크립트, Makefile, Dockerfile)에서 확인되는 명령만 쓴다}}
<!-- portfolio-readme:end run -->

<!-- portfolio-readme:begin extra -->
{{기존 README의 나머지(라이선스, 기여 안내 등)를 "## 기타" 아래 그대로. 없으면 마커만 남긴다}}
<!-- portfolio-readme:end extra -->
