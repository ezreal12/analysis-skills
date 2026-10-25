---
name: portfolio-readme
description: 포트폴리오용 GitHub 저장소 하나를 받아, 기술 면접관이 5~10분에 파악할 수 있는 README와 두 개의 인터랙티브 마크맵(과정 지도, 구조 지도)을 만들고, 독립 리뷰어의 적대적 검증을 거쳐 GitHub Pages로 연결해 반영한다. 시작할 때 repo 정보, 소스 공개 가능 여부, 프로젝트의 가치, 공개 문서에서 말하지 않을 내용을 묻는다. 공개 가능하면 기존 repo의 README를 고쳐 기본 브랜치에 바로 반영하고, 공개 불가능하면 원본은 읽기만 하고 소스 코드 없이 동작 원리만 설명하는 문서 전용 새 repo(기본 public)를 만든다. 사용자가 "포트폴리오 README 만들어", "깃허브 포트폴리오 정리", "이 repo를 포트폴리오용으로", "README에 마크맵 붙여서 정리", "회사 프로젝트를 소스 없이 포트폴리오로 공개", "쇼케이스 repo 만들어", "포트폴리오 README 다시 써줘"처럼 요청하거나, 나중에 portfolio-interview 결과나 실행 영상을 주며 이미 만든 포트폴리오 README에 반영해 달라고 할 때 스킬 이름을 말하지 않아도 사용한다. 면접 질문 인터뷰 자체는 portfolio-interview, 분석 문서만 필요하면 analysis-md-writer, 마크맵만 필요하면 analysis-md-markmap을 쓴다.
---

# 포트폴리오 README 만들기

이 스킬은 GitHub 저장소 하나를 이직용 포트폴리오로 정리한다. 결과물은 세 가지다.

| 결과물 | 위치 | 독자와 목적 |
|---|---|---|
| README | 대상 repo 루트 | 기술 면접관이 면접 전 5~10분 안에 프로젝트와 지원자를 파악한다. 첫 화면 1분에는 무엇을 했고 왜 어려웠고 어디까지 됐는지가 보인다 |
| 과정 지도 | `docs/markmap/process.html` → GitHub Pages | 무엇을 알아내거나 만들려 했고, 어떤 방법과 근거로 어디까지 확인했는지. 막힌 곳과 안 되는 것까지. 꼬리질문을 준비하는 지도다 |
| 구조 지도 | `docs/markmap/structure.html` → GitHub Pages | 이 프로젝트에 처음 합류한 개발자가 알아야 할 것. 평가가 아니라 "여기서 일할 수 있는 상태"가 목표다 |

두 지도의 이름과 링크 문구에는 독자 역할(면접관, 신규 합류 개발자)을 쓰지 않는다. 지도는 독자의 이름이 아니라 **답하는 질문**으로 부른다. 이전 버전이 만든 repo는 `interviewer.html`, `onboarding.html`을 쓰고, 점검 스크립트는 두 이름 쌍을 모두 받는다.

**범위 밖**: 면접 인터뷰와 실행 영상. 이 스킬은 코드, 커밋 이력, 분석 문서로 확인되는 내용만 쓴다. 동기, 기술 선택 이유, 성과 수치처럼 인터뷰가 있어야 알 수 있는 칸은 비워 두고 작업 폴더의 `pending.md`에 적는다. 사용자가 portfolio-interview 결과나 실행 영상을 주면 그때 반영 모드(`references/update-mode.md`)로 채운다. 처음 실행할 때 함께 주면 마지막 단계에서 바로 반영한다.

## 사용자와 합의된 규칙

아래 규칙은 사용자가 직접 정한 것이다. 더 나아 보이는 방법이 있어도 바꾸지 말고, 바꿔야 할 이유가 생기면 사용자에게 먼저 묻는다.

1. **마크맵은 markmap MCP로 만든 HTML만 쓰고, GitHub Pages로만 보여 준다.** README에는 Pages 링크만 둔다. 마크맵의 PNG·SVG·JPG 사본, 마크맵 원본 md, Mermaid 같은 다른 다이어그램은 repo에 넣지 않는다. 정지 이미지는 큰 마크맵에서 글자가 읽히지 않고, 사본이 여러 개면 서로 어긋나기 때문이다.
2. **공개 가능한 repo**: 기존 README를 고쳐 기본 브랜치에 PR 없이 바로 push한다.
3. **공개 불가능한 repo**: 원본은 읽기만 한다. 빈 폴더에서 새 repo를 만들고(기본 public), 소스 코드 없이 동작 원리만 설명한다. 쇼케이스나 논문에서 공개하는 정도가 기준이다(`references/disclosure-rules.md`).
4. **repo의 공개 설정(public/private)은 사용자 지시 없이 바꾸지 않는다.** 기존 repo든 새 repo든 같다.
5. **한 번 실행에 repo 하나**를 처리한다. 여러 개를 받으면 하나씩 순서대로 한다.

아래 규칙은 이 스킬을 처음 쓴 실행에서 얻은 교훈이다. 위 규칙과 같은 무게로 지킨다.

6. **검증을 통과하기 전에는 공개 repo에 push하지 않는다.** 처음 올린 버전이 부족한 채로 한동안 공개되어 있었다. 순서는 점검, 적대적 검증, 사용자 확인, push다(9~10단계).
7. **사용자가 쓰지 않기로 한 내용은 쓰지 않되, 거짓은 쓰지 않는다.** 쓰지 않은 내용이 독자의 이해를 바꾸는 곳에서는 "이 문서에서 다루지 않습니다"라고 밝힌다. 순한 말로 실제를 덮지 않는다. 사용자가 AI 도구 사용을 밝히지 않기로 했다면 "직접 만들었다", "직접 확인해 썼다" 같은 저작 단정도 쓰지 않는다.
8. **다시 돌릴 수 있는 것은 돌린다.** 테스트가 있으면 재실행하고 결과를 쓴다. "다시 실행하지 않았습니다"는 면책이다(`references/verification.md`).
9. **같은 값은 한 곳에서만 정한다.** 숫자와 단정은 사실 원장에 한 번 적고 모든 문서가 그 값을 쓴다.

## 언제 쓰지 않는가

- 면접 예상 질문을 받고 답변을 다듬고 싶을 때 → `portfolio-interview`
- 프로젝트 분석 문서만 필요할 때 → `analysis-md-writer`
- 이미 있는 분석 md를 마크맵으로만 바꿀 때 → `analysis-md-markmap`

## 전제 조건

- `gh`(로그인됨), `git`, Python 3.
- **markmap MCP 서버.** 도구 이름은 서버 등록 이름에 따라 `mcp__markmap__markdown_to_mindmap` 또는 `mcp__markmap-dev__markdown_to_mindmap`이다. 지연 로드 상태면 ToolSearch로 `markdown_to_mindmap`, `list_mindmaps`, `get_mindmap`을 한 번에 로드한다. 서버가 없으면 멈추고 연결이 필요하다고 알린다. 마크맵 HTML을 직접 만들지 않는다.
- **형제 스킬** `analysis-md-writer`, `analysis-md-markmap`. 3단계 분석과 공개 모드의 파일별 상세에 쓴다. 보통 이 `SKILL.md` 폴더의 형제 폴더(`<스킬 폴더>/../analysis-md-writer` 등)에 있다. 실행 전에 존재를 확인하고, 없으면 알린다.
- **서브에이전트를 띄울 수 있는 도구**(Agent 등). 9단계 적대적 검증에 쓴다. 없으면 9단계를 사용자에게 알리고, 리뷰어 프롬프트를 사용자가 다른 세션에서 돌릴 수 있게 `references/review-prompts.md`를 넘긴다. 검증 없이 넘어가지 않는다.
- 이 스킬의 스크립트는 `<스킬 폴더>/scripts/...`로 부른다. `<스킬 폴더>`는 이 `SKILL.md`가 있는 폴더다.

## 작업 폴더

중간 산출물은 대상 repo 밖의 작업 폴더에 둔다. 기본 위치는 현재 작업 디렉터리 아래 `portfolio-readme/<repo 이름>/`이다. 현재 작업 디렉터리가 대상 repo 안이면 그 바깥(상위 폴더)에 만든다. 위치를 정하면 한 줄로 알린다.

```
portfolio-readme/<repo>/
├── state.json          모드, repo, 계정, Pages URL, 분석한 커밋과 브랜치 (반영·재작성 모드가 읽는다)
├── source/             원본 clone. 공개 모드에서는 push할 작업 사본, 비공개 모드에서는 읽기 전용
├── branch-view/        (선택) 분석 브랜치의 읽기 전용 worktree. 리뷰어와 테스트 재실행이 쓴다
├── showcase/           (비공개 모드) 새 repo 작업 폴더
├── analysis/           analysis-md-writer 결과, 인벤토리, 테스트 재실행 출력
├── facts.md            git_facts.py 결과
├── facts-ledger.md     사실 원장. 문서에 쓰는 숫자와 단정의 유일한 출처
├── forbidden.txt       사용자가 쓰지 않기로 한 내용(정규식)
├── maps/               process.md, structure.md 등 마크맵 원본
├── review/             리뷰어 보고서와 종결 표
├── readme-original.md  (공개 모드) 고치기 전 README
├── denylist.txt        (비공개 모드) 공개하면 안 되는 이름
├── coverage.md         (비공개 모드) 원본 구성 요소와 마크맵 노드 대조표
└── pending.md          인터뷰나 영상이 있어야 채울 수 있는 칸, 사용자 결정이 필요한 판단 목록
```

**이 폴더를 repo 안에 두지 않는 이유**: 분석 문서와 마크맵 원본 md가 실수로 커밋되면 1번 규칙을 어기게 되고, 비공개 모드에서는 원본 코드 인용이 공개된다. 또 나중에 반영 모드가 이 폴더의 마크맵 원본을 다시 쓰므로 보고할 때 지우지 말라고 알린다.

`state.json` 형식:

```json
{
  "mode": "public | showcase",
  "source_repo": "owner/name",
  "analyzed_commit": "<분석한 브랜치의 sha>",
  "source_branch": "<분석한 브랜치>",
  "target_repo": "owner/name",
  "target_branch": "main",
  "gh_account": "<쓰기에 사용한 계정>",
  "pages_url": "https://owner.github.io/name/",
  "map_pages": ["process.html", "structure.html"],
  "me": ["<본인 커밋 식별 패턴>"],
  "disclosure": {"ai_use": "disclosed | not_disclosed", "forbidden": "forbidden.txt"},
  "verification": {"rounds": 1, "blockers_open": 0},
  "created": "YYYY-MM-DD",
  "updated": "YYYY-MM-DD",
  "applied": {"interview": null, "video": null}
}
```

## 작업 절차

### 0. 모드 판별

- 사용자가 이미 만든 포트폴리오에 인터뷰 결과나 영상을 반영해 달라고 하면 → `references/update-mode.md`를 따른다.
- 이미 이 스킬로 만든 포트폴리오를 **다시 써 달라**고 하면(문체, 구성, 사실이 마음에 들지 않는 경우) 재작성 모드다. 작업 폴더가 있으면 재사용하고 3단계의 새 분석은 건너뛴다. 대신 1단계의 새 질문(가치 한 문장, 쓰지 않을 내용, 저작 표기)과 4~11단계를 모두 돌린다. README의 섹션 마커 id는 유지하고, 이미 공개된 마크맵 파일 이름을 바꿀지는 사용자에게 묻는다(링크가 끊긴다).
- 작업 폴더에 `state.json`이 이미 있으면, 무엇이 있는지 알리고 "이어서 할지, 처음부터 다시 만들지" 묻는다.
- 그 외는 새로 만들기다. 1단계부터 진행한다.

### 1. 입력 받기

한 번에 많이 묻되, 민감한 항목은 따로 묻는다. 사용자가 이미 말한 것은 다시 묻지 않는다. **빈 응답이나 선택하지 않은 응답은 대답이 아니다.** 같은 질문을 다시 한다.

**기본 (한 메시지)**

1. **원본 GitHub repo**: URL 또는 `owner/name`.
2. **소스 공개 가능 여부**: 공개 가능 / 공개 불가.
3. **공개 불가일 때만**
   - 새 repo 이름. 기본값 `<원본 이름>-portfolio`.
   - 새 repo를 만들 계정. `gh auth status`에 나오는 계정 중에서 고른다.
   - 실명 공개 범위. 회사명, 고객사·서비스명, 게임·제품 이름, 내부 시스템명 중 공개해도 되는 것. 나머지는 `denylist.txt`에 넣는다.
4. **선택**: 이미 있는 portfolio-interview 결과 파일이나 실행 영상.

**내용 (이어서, 항목마다 따로)**

5. **프로젝트의 가치 한 문장.** "이 프로젝트는 무엇을 어떻게 해 본 것인가." 제목이 된다. 제품·게임 이름이 아니라 방법과 대상이어야 한다. 모르겠다고 하면 후보 2~3개를 보여 주고 고르게 한다. 코드와 커밋에서 알 수 없는 정보이므로 추측해서 정하지 않는다.
6. **공개 문서에서 말하지 않을 내용.** 주제나 문장을 받는다. 예: AI 도구 사용, 실패한 시도, 법적으로 민감한 소개 문장, 우회로 읽힐 수 있는 방법. 없으면 "없음"을 기록한다. 받은 내용은 `forbidden.txt`로 옮긴다(`templates/forbidden.txt`).
7. **AI 도구 사용을 밝힐지.** 3단계에서 `facts.md`의 공동 작성자 줄 통계를 보여 준 뒤 확정한다. 밝히지 않기로 하면 저작 단정을 쓰지 않고, 커밋 공동 작성자 줄도 같은 결정을 따른다(`references/writing-guide.md` 27번). 면접에서 규모와 속도를 묻는 질문이 나올 것을 알린다.
8. **분석 범위.** 전체인지, 특정 시점 이후나 핵심 문서만인지. 도입한 도구나 방법이 프로젝트의 주어이면 그 시점을 묻는다.
9. **본인 커밋의 식별.** 공동 작업자가 없다면 모든 커밋을 본인으로 집계해도 되는지.

답을 받으면 다음을 한 번에 알리고 확인을 받는다.

- 모드
- 원본 repo와 clone 위치
- 결과가 반영될 repo와 브랜치
- 사용할 gh 계정
- 작업 폴더
- 분석 문서 출력 경로
- 9단계 검증에 에이전트 4명이 한 회전에 8~15분을 쓴다는 점

이 확인이 analysis-md-writer의 "1-3. 근거를 밝히고 확인을 받는다"를 겸한다. 대상 경로(clone 위치), 그 경로를 고른 근거(사용자가 준 repo), 출력 경로를 빠뜨리지 않는다.

**공개 여부는 추측하지 않는다.** 명시적인 답이 없으면 진행하지 않는다. "공개 가능"으로 잘못 추측하면 회사 코드가 공개되고, 되돌릴 수 없다.

### 2. 원본 확보와 계정 확인

`references/github-ops.md`의 명령을 쓴다.

- **계정**: 원본을 읽을 수 있는 계정과 결과를 쓸 계정이 다를 수 있다. 예를 들어 원본은 회사 계정으로만 보이고, 새 repo는 개인 계정에 만들어야 하는 경우다. 활성 계정을 바꿔야 하면 먼저 알리고 바꾼다. 작업이 끝나면 원래 계정으로 되돌린다.
- **clone**: `<작업 폴더>/source`에 전체 이력으로 받는다. 커밋 이력이 근거 자료라서 shallow clone은 쓰지 않는다. 모든 원격 브랜치를 본다.
- **비공개 모드**: clone 직후 원본의 push 주소를 막는다(`git -C source remote set-url --push origin no-push`). 원본 repo에 실수로 push될 길을 아예 없앤다.
- **공개 모드**: 다음을 확인하고 `state.json`에 적는다.
  - push 권한(`permissions.push`)이 없으면 멈추고 사용자에게 묻는다. 남이 소유한 팀 repo일 수 있다.
  - 기본 브랜치, 공개 설정, 기존 Pages 설정.

### 3. 사실 수집

인터뷰 없이 쓸 수 있는 근거를 모은다. 무엇을 찾을지는 `references/interviewer-questions.md`에 범주별로 정리되어 있다.

1. **본인 커밋 식별.** `gh api user`의 login·name·email과 `git log` 작성자 목록을 대조한다. 맞는 것이 없으면 한 번만 묻는다. 회사 이메일로 커밋했을 수 있다.
2. **커밋 이력 사실.**
   `python <스킬 폴더>/scripts/git_facts.py <작업 폴더>/source --me "<패턴>" --out <작업 폴더>/facts.md`
   기간, 작업일 수, 작성자별 커밋 수, 본인 기여 영역, 수정 성격 커밋, 변경이 몰린 파일, TODO/FIXME, 스택·테스트·CI 단서, **HEAD보다 앞선 브랜치**, **공동 작성자 줄 통계**를 정리한다. 해석은 하지 않는다.
3. **분석할 브랜치를 정한다.** `facts.md`에 앞선 브랜치가 있으면 기본 브랜치에 실제 작업이 없을 수 있다. 사용자에게 어느 브랜치를 기준으로 할지 묻는다. 정하면 해당 브랜치를 읽기 전용 worktree(`branch-view/`)로 열고 `state.json`의 `source_branch`, `analyzed_commit`을 갱신한 뒤 `git_facts.py`를 그 브랜치로 다시 돌린다. 기준 브랜치가 기본 브랜치와 다르다는 사실과 이유를 보고서에 쓴다.
4. **공동 작성자 줄을 사용자에게 보여 주고** 1단계 7번(AI 도구 사용을 밝힐지)을 확정한다.
5. **전체 분석.** analysis-md-writer를 실행한다. 대상은 분석 브랜치의 읽기 전용 사본, 출력은 `<작업 폴더>/analysis/<repo>-analysis.md`로 **반드시 지정한다.** 기본값(`agent-guidance/`나 대상 루트)을 쓰면 공개 모드에서 분석 문서가 repo 안에 생겨 커밋될 수 있다. 파일이 많으면 인벤토리를 만들어 영역별로 나눠 서브에이전트에 맡긴다. 이 분석이 구조 지도의 재료이자, README의 "구조" 절을 쓰는 근거다.
6. 원본 README, docs, 설정, 테스트, CI 파일을 읽어 8개 범주의 근거를 채운다. 작업 일지나 학습 기록 같은 문서가 있으면 읽는다. 다만 문서의 문장은 그 문서 작성자의 주장이므로 코드·커밋과 대조한 뒤에 쓴다.
7. **사실 원장을 만든다.** `templates/facts-ledger.md`를 `<작업 폴더>/facts-ledger.md`로 복사하고, README와 지도에 쓸 숫자·순번·개수·단정을 명령으로 다시 세어 적는다(근거 열에 명령). 세는 단위가 다른 값은 다른 행으로 적는다.
8. **테스트 재실행.** 테스트가 있으면 `references/verification.md`의 절차로 돌리고 결과를 `analysis/test-rerun.txt`와 사실 원장에 적는다.

### 4. 마크맵 원본 작성 (`<작업 폴더>/maps/`)

두 지도는 답하는 질문이 다르다. 같은 내용을 두 번 쓰지 말고 맞는 쪽에만 넣는다. 작성 전에 `references/writing-guide.md`의 F절(마크맵)을 읽는다.

| | 과정 지도 | 구조 지도 |
|---|---|---|
| 질문 | 무엇을 어떤 방법으로 어디까지 확인했나 | 나는 여기서 어떻게 일하나 |
| 단위 | 근거가 붙은 주장과 한계 | 구성 요소(공개 모드는 파일까지) |
| 노드 수 | 60~110개 | 제한 없음. 처음엔 2단계까지만 펼침 |
| 완성 기준 | 첫 화면(2단계)만 읽어도 결과와 한계가 보인다 | 독자 시나리오 30개 중 YES(약함 포함) 15개 이상, NO 3개 이하 |

**4-1. 과정 지도**: `templates/process-map.md`를 채워 `maps/process.md`로 저장한다. 작성 메모 주석은 지운다. 근거가 하나도 없는 범주의 가지는 만들지 않고 `pending.md`에 적는다.

**4-2. 구조 지도**

- **공개 모드**
  1. `templates/structure-map-public.md`의 안내 가지를 채워 `maps/structure-guide.md`로 저장한다.
  2. 파일별 상세는 analysis-md-markmap 문서의 2단계(변환), 3단계(라벨 다듬기), 7단계(개수 검증)를 그대로 따라 `maps/structure-detail.md`를 만든다. `OK: all counts match.`를 확인한다. 그 스킬의 5단계(MCP 호출)는 하지 않는다. 합친 뒤 한 번만 호출한다.
  3. 둘을 합친다. 로컬 절대 경로는 이 단계에서 repo 기준 상대 경로와 GitHub 링크로 바뀐다.
     `python <스킬 폴더>/scripts/build_structure_map.py --guide maps/structure-guide.md --detail maps/structure-detail.md --source-root <작업 폴더>/source --repo-url https://github.com/<owner>/<repo> --ref <analyzed_commit> --out maps/structure.md`
- **비공개 모드**: `templates/structure-map-showcase.md`로 구성 요소 단위 구조 지도를 쓴다. 파일 이름, 함수 이름, 코드는 넣지 않는다. 원본의 최상위 모듈과 구성 요소가 모두 어느 노드엔가 들어갔는지 `coverage.md`에 표로 대조해 둔다. 이것이 비공개 모드의 "모든 내용" 기준이다.

**markmap MCP 작성 규칙** (두 지도 공통. 어기면 MCP가 거부한다)

- 라벨은 60자 안팎의 짧은 명사구 또는 결론 구절로 쓴다. 설명, 근거, 수치는 라벨에 넣지 않는다. 다만 첫 화면을 읽는 사람이 결과와 한계를 알 수 있게 **라벨이 결론을 말하게** 한다.
- 설명은 노드 아래 `> ` 인용(상세)에 쓴다. 문단으로 쓰지 말고 표, 번호 목록, 불릿 중 내용에 맞는 구조로 쓴다. 블록 사이는 `>` 한 줄로 나눈다. `> **내용**: …` 형태의 굵은 라벨 줄은 쓰지 않는다.
- 공개 모드의 근거는 링크로 단다. 줄은 `https://github.com/<o>/<r>/blob/<analyzed_commit>/<경로>#L10-L20`, 커밋은 `.../commit/<sha>` 형식이다.
- 비공개 모드에는 원본 repo로 가는 링크를 넣지 않는다.

### 5. README 작성

- **공개 모드**:
  1. 기존 README를 `readme-original.md`로 복사해 둔다.
  2. `templates/README-public.md` 구조로 다시 쓴다.
  3. 기존 README의 설치·실행·설정·사용법은 문장을 바꾸지 않고 "실행 방법" 섹션으로 옮긴다. 라이선스나 기여 안내 같은 나머지는 "기타"로 옮긴다. 배지와 스크린샷은 header 섹션 아래에 그대로 둔다. 기존 내용이 코드와 어긋나 보여도 고치지 말고 보고할 때 알린다. 사용자가 쓴 글이기 때문이다.
- **비공개 모드**: `<작업 폴더>/showcase/README.md`에 `templates/README-showcase.md` 구조로 쓴다.
- **쓰기 전에** `references/writing-guide.md`를 읽는다. 첫 화면 질문/답 표, 상태 표, 결정과 대안, 값이 있는 실패 한 건, 한계를 구체 사실로 시작하는 문단이 핵심이다. "내가 한 일" 같은 제목, 굵은 라벨 불릿 나열, 결산 문장, 저작 단정을 쓰지 않는다.
- **섹션 마커**: 모든 섹션은 `<!-- portfolio-readme:begin <id> -->`와 `<!-- portfolio-readme:end <id> -->` 사이에 둔다. GitHub 화면에는 보이지 않는다. 반영 모드가 이 마커로 섹션을 찾아 바꾸므로 지우지 않는다. 근거가 없는 섹션은 마커 한 쌍만 남기고 비워 둔다. 마커 id는 고정이고 섹션 제목은 내용에 맞게 쓴다(id와 제목의 대응은 템플릿).
- **공개 결과물에 미완성 표시를 드러내지 않는다.** "작성 예정", "[확인 필요]", "TODO: 인터뷰" 같은 문구는 쓰지 않는다. 빈 칸은 `pending.md`에 적는다.
- README와 과정 지도는 같은 사실을 같은 값으로 말해야 한다. 값은 사실 원장에서만 가져온다.

### 6. 비공개 모드: 공개용 가공과 유출 검사

`references/disclosure-rules.md`의 기준으로 README와 마크맵 원본을 가공한다. 그다음 검사한다.

```
python <스킬 폴더>/scripts/check_public_leak.py --source <작업 폴더>/source \
  --target <작업 폴더>/showcase --target <작업 폴더>/maps \
  --deny <작업 폴더>/denylist.txt
```

- **오류(ERROR)가 0개가 될 때까지 고친다.** 원본과 같은 줄, 코드 파일, 비밀값, 내부 주소, 로컬 경로, 금지어가 여기에 해당한다.
- **경고(WARN)는 하나씩 판단한다.** 파일 이름, 정의된 식별자, 원본에 나온 호스트, 이메일이 여기에 해당한다. 일반화하거나, 공개해도 되는 이유가 분명하면 사용자 확인을 받아 `--allow` 목록에 넣는다.
- 7단계에서 HTML을 만든 뒤 `--target`에 HTML이 들어간 showcase 폴더를 넣고 한 번 더 돌린다. HTML의 라이브러리 보일러플레이트는 스크립트가 건너뛴다. 지도의 내용은 `maps/`의 md로 검사된다.
- 위험할 수 있는 서술의 깊이는 `references/disclosure-rules.md` 7절로 판단하고, 판단이 필요한 항목은 사용자에게 묻는다.

### 7. 마크맵 HTML 생성

1. `markdown_to_mindmap`을 마크맵마다 한 번씩 호출한다.
   - `inputPath`: `maps/process.md` 또는 `maps/structure.md`의 절대 경로
   - `filename`: `markmap-<repo>-process` / `markmap-<repo>-structure`
   - `format`: `html`
2. `quality_check_failed`가 나오면 `problems`와 `how_to_fix`대로 md를 고쳐 다시 호출한다. `skipQualityCheck`는 쓰지 않는다. 품질 검사는 가독성을 지키는 장치다. 문장 단위로 쪼개 자동 변환하면 어색하게 끊기므로, 거부된 상세는 직접 표나 목록으로 다시 쓴다.
3. 결과의 `htmlFilePath`를 대상 repo 작업 사본의 `docs/markmap/process.html`, `docs/markmap/structure.html`로 복사한다.
   - 공개 모드: `source/docs/markmap/`
   - 비공개 모드: `showcase/docs/markmap/`
4. Pages를 새로 켜는 경우 `docs/.nojekyll`(빈 파일)도 만든다. Jekyll 처리를 건너뛰어 HTML이 그대로 서빙되게 한다.

### 8. 기계 점검

리뷰어를 부르기 전에 기계가 잡을 수 있는 것을 모두 통과시킨다. 각 스크립트는 오류가 있으면 종료 코드 1로 끝난다.

```
python <스킬 폴더>/scripts/check_style.py <README.md> <maps/process.md> <maps/structure.md>
python <스킬 폴더>/scripts/check_ledger.py <작업 폴더>/facts-ledger.md <README.md> <maps/process.md> <maps/structure.md>
python <스킬 폴더>/scripts/check_forbidden.py <작업 폴더>/forbidden.txt <README.md> <maps> <docs/markmap>   # 1단계 6번에서 받은 내용이 있을 때
python <스킬 폴더>/scripts/check_portfolio_repo.py <repo 작업 사본> --mode public|showcase \
  --pages-url <예상 Pages URL> --local-root <작업 폴더> [--forbid <원본 repo URL>]
```

- `check_style.py`의 경고는 하나씩 판단한다. 수정 전후 계수를 `review/style-counts.md`에 남긴다. 한 지표만으로 문장을 비틀지 않고, 고치다가 새 대구·결산 문장을 만들지 않는다.
- `check_portfolio_repo.py`: 섹션 마커, 필수 섹션, 남은 자리표시(`{{ }}`), 미완성 문구, 마크맵 이미지나 원본 md 첨부, Mermaid, 마크맵 링크와 지도 이름의 독자 역할, 로컬 경로(홈 폴더와 작업 폴더)를 검사한다. 비공개 모드에서는 `--forbid`에 원본 repo URL과 이름을 넣는다.
- **스크립트가 보지 못하는 것**은 9단계 리뷰어가 본다.

### 9. 적대적 검증

`references/verification.md`와 `references/review-prompts.md`를 따른다. 요약:

1. 서로의 결과를 모르는 리뷰어 4명을 병렬로 띄운다: 외부 독자(A), 처음 합류한 개발자(B), 사실 대조(C), 공개 범위와 문체(D). 리뷰어에게 내 결론이나 가설을 주지 않는다.
2. 지적을 blocker / major / minor로 분류하고 종결 표를 만든다. 숫자와 순번은 명령으로 다시 세어 사실 원장을 고친다.
3. 고친 뒤 회귀 검수(E) 한 명이 종결 표, 수정이 만든 새 주장, 금지 내용 재감사, 문체 계수 비교를 한다.
4. 게이트: 8단계 점검 통과, blocker 0, 금지 주제 적중 0. 사용자 결정이 필요해서 닫을 수 없는 항목은 **판단 목록**에 올린다.
5. 기본은 1회전이다. blocker가 구조 수준이면 해당 리뷰어를 다시 돌린다.

수정 뒤에는 7단계(HTML 재생성)와 8단계(점검)를 다시 돌린다.

### 10. 반영

**push 전에 한 번 확인을 받는다.** 보여 줄 것:

- 변경되거나 새로 생기는 파일 목록
- 반영할 repo와 브랜치
- 사용할 계정
- 비공개 모드면 유출 검사 결과
- 9단계 게이트 결과와 **판단 목록**(쓰지 않기로 한 내용 때문에 생길 면접 질문, 증거 자료 유무, 깊이를 줄인 서술)

공개 repo에 push하거나 새 repo를 만드는 일은 되돌리기 어렵다. 그래서 이 한 번의 확인은 생략하지 않는다. 승인 전에는 새 repo를 만들지도 않는다.

- **커밋**: 바뀐 파일을 이름으로 지정해 add한다(`git add -A` 금지). 커밋 작성자는 1단계에서 확인한 계정이다. **커밋 공동 작성자 줄은 1단계 7번의 결정을 따른다.** AI 도구 사용을 밝히지 않기로 했다면 붙이지 않는다. 이미 push된 이전 커밋에 줄이 있으면 이력을 고치지 말고 사용자에게 사실만 알린다.
- **공개 모드**: `source/`에서 기본 브랜치에 커밋하고 push한다. PR은 만들지 않는다.
- **비공개 모드**:
  1. 같은 이름의 repo가 없는지 먼저 확인한다.
  2. `showcase/`에서 `git init -b main` 후 커밋한다.
  3. `gh repo create <계정>/<이름> --public --source <작업 폴더>/showcase --push`로 만든다.
  - 원본을 clone하거나 fork해서 만들지 않는다. 소스 파일을 지워도 커밋 이력에 그대로 남는다.
- **Pages**: `references/github-ops.md`의 절차로 상태를 확인하고 켠다.
  - 이미 다른 설정으로 Pages를 쓰고 있으면 바꾸지 말고 묻는다.
  - Pages를 켤 수 없으면(예: 무료 플랜의 private repo) 공개 설정을 바꾸지 말고 이유와 선택지를 알린다.
  - 실제 Pages URL이 README에 적은 URL과 다르면(커스텀 도메인 등) README 링크를 고쳐 다시 push한다.
  - 빌드가 끝나면 두 마크맵 URL이 HTTP 200을 돌려주는지 확인하고, 새 내용이 실제로 서빙되는지 한 줄을 확인한다.

### 11. 보고

다음을 짧게 알린다.

- repo URL, 두 마크맵 Pages URL, 모드, 사용한 계정(전환했다면 되돌렸는지), 분석한 브랜치와 커밋.
- 검증 결과: 각 스크립트의 최종 줄, 리뷰어 판정, 고친 blocker의 종류.
- 테스트 재실행 결과와, 임시로 만든 가상환경·worktree의 위치와 정리 여부.
- **판단 목록**: 사용자가 결정했거나 아직 정해야 할 것.
- `pending.md` 요약: 인터뷰가 있어야 채울 칸이 몇 개인지, 영상 자리.
- 기존 README에서 코드와 어긋나 보였던 내용(공개 모드).
- 작업 폴더 위치. 반영 모드에서 다시 쓰니 지우지 말라는 안내.
- 사용자의 로컬 사본이 따로 있다면 `git pull`이 필요하다는 안내(공개 모드).

## 작성 원칙

문장 규칙은 `references/writing-guide.md`가 정한다. 여기에는 흔들리면 안 되는 것만 둔다.

- **확인된 것만 쓴다.** 코드, 커밋, 문서로 확인되는 사실만 쓰고 근거를 남긴다. 쓰다가 문장을 매끄럽게 채우고 싶어지면 근거를 찾거나 문장을 지운다.
- **팀 성과와 본인 기여를 구분한다.** 기여 범위는 산출물과 결정으로 쓴다. 팀이 한 일을 "제가 했습니다"로 바꾸지 않는다.
- **인터뷰가 필요한 내용은 비워 둔다.** 동기, 기술을 고른 이유와 대안, 문제를 좁힌 경위, 성과 수치, "지금이라면 다르게"는 `pending.md`로 보낸다. 커밋 메시지나 코드 주석에 이유가 적혀 있으면 그것은 근거다.
- **식별자는 원문 그대로** 쓴다(공개 모드). 라이브러리, 모듈, 설정 이름을 바꿔 부르지 않는다.
- **한국어, "~합니다" 체**를 기본으로 한다. 사용자가 다른 언어를 원하면 따른다. 기존 README에서 옮긴 부분은 원래 언어 그대로 둔다.
- **분량**은 면접관이 5~10분 안에 읽을 정도로 한다. 깊이는 지도가 맡는다.

## 하지 말아야 할 것

- 공개 여부를 추측하고 진행하기
- 프로젝트의 가치를 추측해서 제목으로 정하기
- 마크맵 이미지(PNG·SVG·JPG)나 마크맵 원본 md를 repo에 넣기, Mermaid 등 다른 다이어그램 쓰기
- 마크맵 HTML을 MCP 없이 직접 만들기, `skipQualityCheck`로 품질 검사 피하기
- 지도의 이름이나 링크 문구에 독자 역할(면접관, 신규 합류 개발자) 쓰기
- 사용자 지시 없이 repo 공개 설정 바꾸기, 기존 Pages 설정 바꾸기
- 비공개 모드에서 원본 repo에 쓰기, 원본을 clone·fork해서 새 repo 만들기, 유출 검사 오류가 남은 채 push하기
- 공개 모드에서 PR 만들기(사용자가 요청한 경우는 예외)
- 분석 문서나 작업 파일을 대상 repo 안에 만들기
- 동기, 이유, 수치, 경위를 추측으로 채우기, 미완성 문구를 공개 결과물에 남기기
- 적대적 검증을 건너뛰고 push하기, 리뷰어에게 내 결론을 알려 주고 확인만 시키기
- 다시 돌릴 수 있는 테스트를 "다시 실행하지 않았습니다"로 때우기
- 구현 때문에 당연히 일치하는 값을 대표 근거로 쓰기
- 사용자가 쓰지 않기로 한 내용을 월 이름이나 순한 표현으로 바꿔 다시 쓰기
- 사용자가 밝히지 않기로 한 AI 도구 사용을 암시하는 저작 단정 쓰기
- 계정을 전환한 뒤 되돌리지 않기

## 참고 자료

| 파일 | 언제 읽나 |
|---|---|
| `references/writing-guide.md` | 4~5단계. 문장, 구조, 증거, 정직성 규칙과 이번 실행에서 실제로 난 오류 유형 |
| `references/interviewer-questions.md` | 3~5단계. 면접관이 궁금해하는 8개 범주, 인터뷰 없이 쓸 수 있는 범위, 근거 찾는 곳 |
| `references/verification.md` | 3단계(테스트 재실행)와 9단계. 적대적 검증 절차, 독자 시나리오, 게이트 |
| `references/review-prompts.md` | 9단계. 리뷰어 프롬프트 5종 |
| `references/disclosure-rules.md` | 1단계 6번과 비공개 모드 4~6단계. 공개 수준, 쓰지 않기로 한 내용, 위험한 서술의 깊이, 유출 검사 처리 |
| `references/github-ops.md` | 2단계, 10단계. 계정, clone, 권한, repo 생성, Pages 명령 |
| `references/update-mode.md` | 인터뷰 결과나 영상을 반영할 때 |
| `templates/` | README 2종, 마크맵 원본 3종(`process-map`, `structure-map-public`, `structure-map-showcase`), `facts-ledger.md`, `forbidden.txt`, `pending.md` |
| `scripts/git_facts.py` | 커밋 이력 사실, 앞선 브랜치, 공동 작성자 줄 수집 |
| `scripts/build_structure_map.py` | 공개 모드에서 안내 가지와 파일별 상세를 합침 |
| `scripts/check_style.py` | 8단계. 문체 계수와 하드 오류 |
| `scripts/check_ledger.py` | 8단계. 문서 사이 숫자·단정 일치 |
| `scripts/check_forbidden.py` | 8단계. 쓰지 않기로 한 내용 |
| `scripts/check_public_leak.py` | 비공개 모드 유출 검사 |
| `scripts/check_portfolio_repo.py` | push 전 결과 repo 검사 |
