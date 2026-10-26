# analysis-skills

프로젝트 분석 결과를 Markdown과 마인드맵으로 정리하고, 그 결과로 포트폴리오 README를 만드는 에이전트 스킬 모음입니다. Claude Code와 opencode에서 같은 파일을 사용합니다.

| 스킬 | 하는 일 | 필요한 것 |
| --- | --- | --- |
| `analysis-md-writer` | 프로젝트의 모든 파일을 읽고, 파일별로 **핵심 — 꼭 알아야 할 내용**(문단 설명)과 **세부 내용**(접힌 토글)으로 나눈 분석 문서를 씁니다. | 없음 |
| `analysis-md-markmap` | 위 형식의 분석 문서를 **markmap-dev MCP 서버**로 인터랙티브 마인드맵 HTML로 바꿉니다. | markmap-dev MCP 서버, Node.js |
| `portfolio-readme` | GitHub 저장소 하나를 포트폴리오로 정리합니다. 면접관이 5~10분에 파악할 수 있는 README와 두 개의 마크맵(과정 지도, 구조 지도)을 만들고, 독립 리뷰어의 적대적 검증을 거친 뒤 GitHub Pages로 연결합니다. 소스 공개가 불가능한 프로젝트는 코드 없이 동작 원리만 담은 새 repo를 만듭니다. | 위 두 스킬, markmap MCP 서버, `gh` CLI |

`analysis-md-writer`와 `analysis-md-markmap`은 순서대로 쓰는 것이 기본입니다. 먼저 `analysis-md-writer`로 문서를 만들고, 그다음 `analysis-md-markmap`으로 마인드맵을 만듭니다. `portfolio-readme`는 두 스킬을 내부에서 차례로 씁니다.

```
analysis-skills/
├── README.md
└── skills/
    ├── analysis-md-writer/
    │   ├── SKILL.md
    │   ├── scripts/check_analysis_md.py
    │   └── templates/analysis-template.md
    ├── analysis-md-markmap/
    │   ├── SKILL.md
    │   └── scripts/
    │       ├── prepare_mindmap_md.py
    │       └── verify_mindmap_counts.py
    └── portfolio-readme/
        ├── SKILL.md
        ├── references/        작성 지침, 적대적 검증 절차, 리뷰어 프롬프트, 면접관 질문 범주, 비공개 공개 기준, GitHub 명령, 반영 모드
        ├── templates/         README 2종, 마크맵 원본 3종, 사실 원장, 금지 주제, pending.md
        └── scripts/
            ├── git_facts.py          커밋 사실, 앞선 브랜치, 공동 작성자 줄
            ├── build_structure_map.py
            ├── check_style.py        문체 계수
            ├── check_ledger.py       문서 사이 숫자 일치
            ├── check_forbidden.py    쓰지 않기로 한 내용
            ├── check_public_leak.py
            └── check_portfolio_repo.py
```

---

## 1. 설치

스킬은 폴더 단위로 동작합니다. 스킬 폴더 안에 `SKILL.md`가 있으면 두 도구 모두 인식합니다.

### 1-1. 저장소 받기

```bash
git clone <이 저장소의 URL> analysis-skills
```

### 1-2. Claude Code (전역 설치)

Claude Code는 `~/.claude/skills/<스킬 이름>/` 경로의 스킬을 모든 프로젝트에서 읽습니다.

**방법 A — 복사 (가장 단순)**

```bash
mkdir -p ~/.claude/skills
cp -r analysis-skills/skills/analysis-md-writer  ~/.claude/skills/
cp -r analysis-skills/skills/analysis-md-markmap ~/.claude/skills/
cp -r analysis-skills/skills/portfolio-readme    ~/.claude/skills/
```

**방법 B — 링크 (저장소에서 고친 내용이 바로 반영됨, 스킬을 개발할 때 권장)**

macOS / Linux:

```bash
mkdir -p ~/.claude/skills
ln -s "$PWD/analysis-skills/skills/analysis-md-writer"  ~/.claude/skills/analysis-md-writer
ln -s "$PWD/analysis-skills/skills/analysis-md-markmap" ~/.claude/skills/analysis-md-markmap
ln -s "$PWD/analysis-skills/skills/portfolio-readme"    ~/.claude/skills/portfolio-readme
```

Windows (PowerShell, 관리자 권한 없이 동작하는 정션 사용):

```powershell
$repo = "C:\path\to\analysis-skills\skills"
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
New-Item -ItemType Junction -Path "$HOME\.claude\skills\analysis-md-writer"  -Target "$repo\analysis-md-writer"
New-Item -ItemType Junction -Path "$HOME\.claude\skills\analysis-md-markmap" -Target "$repo\analysis-md-markmap"
New-Item -ItemType Junction -Path "$HOME\.claude\skills\portfolio-readme"    -Target "$repo\portfolio-readme"
```

`portfolio-readme`는 형제 폴더의 `analysis-md-writer`, `analysis-md-markmap`을 함께 쓰므로 세 스킬을 같은 위치에 설치하세요.

> 정션을 지울 때는 `cmd /c rmdir <경로>`를 쓰세요. `Remove-Item -Recurse`는 저장소 원본까지 지울 수 있습니다.

설치 확인: Claude Code를 실행한 뒤 `/` 를 입력하면 `analysis-md-writer`, `analysis-md-markmap`, `portfolio-readme`가 목록에 보입니다.

### 1-3. opencode

opencode는 다음 경로에서 스킬을 찾습니다.

| 범위 | 경로 |
| --- | --- |
| 프로젝트 전용 | `<프로젝트>/.opencode/skills/<스킬 이름>/SKILL.md` |
| 전역 | `~/.config/opencode/skills/<스킬 이름>/SKILL.md` |
| 전역 (Claude 호환) | `~/.claude/skills/<스킬 이름>/SKILL.md` |

**로컬 스코프(이 저장소에서만).** 프로젝트 뿌리에 `opencode.json`을 두고 `skills.paths`로 `skills/`를 가리킨다. 복사와 링크가 필요 없다. 원본은 이 저장소의 `skills/` 한 곳에만 있다.

```json
{
  "$schema": "https://opencode.ai/config.json",
  "skills": { "paths": ["./skills"] }
}
```

확인은 프로젝트 폴더에서 한다.

```bash
opencode debug skill
```

`location`이 이 저장소의 `skills/...`이면 로컬 스코프다. 다른 폴더에서 같은 명령을 실행해 세 스킬이 보이지 않아야 전역 설치가 없다. 전역 정션이 남아 있으면 `cmd /c rmdir "%USERPROFILE%\.claude\skills\<스킬 이름>"`로 지운다. 정션을 지워도 원본은 남는다. `opencode.json`은 시작할 때 한 번만 읽는다. 바꾸면 TUI를 다시 시작한다.

**Claude Code에 이미 설치했다면 추가 작업이 없습니다.** opencode는 `~/.claude/skills/`를 그대로 읽습니다. 이 호환 경로가 꺼져 있지 않은지만 확인하세요 (`opencode.jsonc`에 `claude_code` 관련 스킬 로딩 설정이 있는 경우).

opencode 전용 전역 경로에 따로 두고 싶다면:

```bash
mkdir -p ~/.config/opencode/skills
cp -r analysis-skills/skills/analysis-md-writer  ~/.config/opencode/skills/
cp -r analysis-skills/skills/analysis-md-markmap ~/.config/opencode/skills/
cp -r analysis-skills/skills/portfolio-readme    ~/.config/opencode/skills/
```

스킬 권한이 막혀 있으면 로드되지 않습니다. `opencode.jsonc`의 `permission.skill`에서 `analysis-md-*`와 `portfolio-readme`가 `allow`인지 확인하세요.

---

## 2. markmap-dev MCP 서버 설치 (`analysis-md-markmap`에 필요)

`analysis-md-markmap`은 마인드맵 생성을 MCP 서버에 맡깁니다. 서버는 npm 패키지 `@jinzcdev/markmap-mcp-server`입니다.

```bash
npm install -g @jinzcdev/markmap-mcp-server
```

Claude Code에 서버를 등록합니다. 아래 명령은 stdio 방식 등록 예시입니다. 이미 다른 방식으로 등록했다면 그대로 두면 됩니다.

```bash
claude mcp add --transport stdio markmap-dev -- npx -y @jinzcdev/markmap-mcp-server
claude mcp list   # markmap-dev 가 connected 로 보이는지 확인
```

opencode는 `opencode.jsonc`의 `mcp` 항목에 같은 서버를 등록합니다. 출력 디렉터리(`MARKMAP_DIR`)와 품질 검사 모드(`MARKMAP_QUALITY`)를 함께 지정할 수 있습니다.

```jsonc
"mcp": {
  "markmap": {
    "type": "local",
    "command": ["npx", "-y", "@jinzcdev/markmap-mcp-server"],
    "environment": {
      "MARKMAP_DIR": "C:\\Users\\<사용자>\\.markmap-mcp",
      "MARKMAP_OPEN": "never",
      "MARKMAP_RETURN_MODE": "path",
      "MARKMAP_QUALITY": "enforce"
    }
  }
}
```

> 위 `opencode.jsonc` 형식은 제가 설정 예시로 정리한 것입니다. 실제 키 이름은 사용 중인 opencode 버전의 문서를 확인하세요.

---

## 3. 사용 방법

### 3-1. 분석 문서 만들기 (`analysis-md-writer`)

Claude Code와 opencode 모두 자연어로 요청하면 됩니다.

```
이 프로젝트(C:\...\my-project)의 파일을 전부 읽고 핵심/세부로 나눈 분석 md를 만들어줘.
```

Claude Code에서는 스킬 이름을 직접 입력할 수도 있습니다.

```
/analysis-md-writer C:\...\my-project
```

스킬이 하는 일은 다음과 같습니다.

1. 대상 범위, 분석 단위, 출력 경로를 정합니다. 기본 출력 위치는 `<대상>/agent-guidance/`입니다.
   - 대상 경로를 사용자가 명시하지 않으면 세션 작업 디렉터리를 기준으로 삼고, **왜 그 경로를 골랐는지와 출력 경로를 먼저 알린 뒤 확인을 받습니다.** 확인 전에는 파일을 읽지 않습니다.
   - 이 스킬이 설치된 폴더나 같은 작업 공간의 다른 저장소는 대상 후보로 삼지 않습니다.
2. 모든 파일을 끝까지 읽고 인벤토리를 만듭니다.
3. 파일별로 핵심 항목과 세부 항목을 나눕니다.
4. 템플릿(`templates/analysis-template.md`)을 채워 md를 씁니다.
5. 구조 검사를 실행합니다.

구조 검사를 직접 실행할 수도 있습니다.

```bash
python skills/analysis-md-writer/scripts/check_analysis_md.py <분석.md> [인벤토리.txt]
```

### 3-2. 마인드맵 만들기 (`analysis-md-markmap`)

```
analysis-md-writer 형식으로 된 <분석.md>를 마크맵으로 만들어줘.
```

Claude Code에서는 다음처럼 쓸 수 있습니다.

```
/analysis-md-markmap <분석.md>
```

스킬이 하는 일은 다음과 같습니다.

1. `prepare_mindmap_md.py`로 마크맵 입력 형식으로 바꿉니다. 원문 문장은 바꾸지 않고 구조만 바꿉니다.
2. 자동 생성된 노드 라벨을 짧게 다듬습니다.
3. `markdown_to_mindmap`으로 HTML을 만듭니다.
4. `verify_mindmap_counts.py`로 원본과 개수가 같은지 확인합니다.

결과 HTML은 MCP 서버의 출력 디렉터리(`MARKMAP_DIR`, 기본 `C:\Users\<사용자>\.markmap-mcp\`)에 저장됩니다. 브라우저로 열어 확인하세요.

검증 스크립트는 직접 실행할 수도 있습니다.

```bash
python skills/analysis-md-markmap/scripts/verify_mindmap_counts.py <원본 분석.md> <변환된 md>
```

`OK: all counts match.`가 나와야 완료입니다.

### 3-3. 포트폴리오 README 만들기 (`portfolio-readme`)

```
https://github.com/<owner>/<repo> 를 포트폴리오 README로 정리해줘. 소스는 공개 가능해.
```

Claude Code에서는 다음처럼 쓸 수 있습니다.

```
/portfolio-readme https://github.com/<owner>/<repo>
```

스킬은 먼저 repo와 **소스 공개 가능 여부**를 묻고, 이어서 프로젝트의 **가치 한 문장**, 공개 문서에서 **말하지 않을 내용**, AI 도구 사용을 밝힐지를 묻습니다.

| 공개 여부 | 결과 |
| --- | --- |
| 공개 가능 | 기존 repo의 README를 고쳐 기본 브랜치에 바로 반영합니다. |
| 공개 불가 | 원본은 읽기만 하고, 코드 없이 동작 원리만 담은 새 repo(기본 public)를 만듭니다. 올리기 전에 원본 코드가 섞이지 않았는지 검사합니다. |

어느 쪽이든 결과 repo에는 README와 `docs/markmap/`의 마크맵 HTML 2개(`process.html` 과정 지도, `structure.html` 구조 지도)가 들어가고, 마크맵은 GitHub Pages로 열립니다. 지도 이름에는 독자 역할을 쓰지 않습니다. 마크맵 이미지 사본이나 Mermaid는 쓰지 않습니다.

초안은 push 전에 기계 점검(문체, 숫자 일치, 금지 주제, 유출)을 통과하고, 서로의 결과를 모르는 리뷰어 에이전트 4명(외부 독자, 처음 합류한 개발자, 사실 대조, 공개 범위와 문체)이 공격적으로 검증합니다. 한 회전에 8~15분이 걸립니다. 테스트가 있는 프로젝트는 임시 가상환경에서 다시 돌려 결과를 문서에 씁니다. 검증 게이트를 통과한 뒤 push와 repo 생성 전에 한 번 확인을 받습니다.

인터뷰가 있어야 알 수 있는 내용(동기, 기술 선택 이유, 성과 수치)은 비워 두고 작업 폴더(`./portfolio-readme/<repo>/pending.md`)에 적어 둡니다. 나중에 `portfolio-interview` 결과나 실행 영상을 주면서 반영해 달라고 하면 그 칸을 채웁니다. 이때 작업 폴더가 필요하므로 지우지 마세요.

### 3-4. opencode에서 쓰기

opencode에서도 같은 요청을 하면 됩니다. 에이전트가 `skill` 도구로 `analysis-md-writer` 또는 `analysis-md-markmap`을 불러 씁니다. 스킬을 직접 지정하려면 이름을 함께 적으세요.

```
analysis-md-markmap 스킬을 사용해서 <분석.md>를 마인드맵으로 만들어줘.
```

---

## 4. 개발 방법

- 스킬 원본은 이 저장소의 `skills/` 아래에만 있습니다. 전역 경로(`~/.claude/skills/`)에는 복사본이 아니라 링크를 두는 것을 권장합니다.
- 스킬을 고칠 때는 `SKILL.md`, `scripts/`, `templates/`를 수정하고, 바뀐 내용을 커밋하세요.
- 스크립트를 고쳤다면 같은 문서로 변환과 검증을 다시 돌려 개수가 맞는지 확인하세요.
- 스킬 설명(`description`)은 에이전트가 언제 스킬을 쓸지 정하는 근거입니다. 바꿀 때는 트리거 문구를 함께 확인하세요.

## 주의

- `analysis-md-writer`는 큰 프로젝트에서 시간이 오래 걸립니다. 파일이 많으면 여러 에이전트로 나눠 작업합니다.
- 검증 스크립트는 개수만 비교합니다. 라벨을 손본 뒤에는 원문과 직접 대조하세요.
- 마크맵 HTML은 d3와 markmap을 CDN에서 불러오므로 보려면 인터넷 연결이 필요합니다.
- `portfolio-readme`의 유출 검사(`check_public_leak.py`)는 같은 문자열만 찾습니다. 비공개 프로젝트는 push 전에 결과물을 직접 읽어 보세요.
- `portfolio-readme`의 문체 점검(`check_style.py`)은 신호를 세는 도구입니다. 한 지표만으로 글을 판정하지 말고, 적대적 검증의 리뷰어 판단과 함께 쓰세요.
