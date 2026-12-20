# analysis-skills

Last updated: 2026-12-20

프로젝트의 모든 파일을 읽어 분석 Markdown을 작성하고, 이를 인터랙티브 markmap HTML로 변환하며, GitHub 저장소를 포트폴리오 README와 GitHub Pages로 정리하는 에이전트 스킬 3종 모음입니다. Claude Code와 opencode에서 같은 파일을 사용합니다.

## 주요 기능

| Skill | 하는 일 | 요구사항 |
| --- | --- | --- |
| `analysis-md-writer` | 대상 프로젝트의 모든 파일을 읽고, 파일별로 `**Core — what you must know**` 본문과 접힌 `<details>` 상세를 담은 분석 Markdown을 작성 | 없음 |
| `analysis-md-markmap` | `analysis-md-writer` 형식의 분석 문서를 markmap-dev MCP 서버로 인터랙티브 markmap HTML로 변환 | markmap-dev MCP 서버, Node.js |
| `portfolio-readme` | GitHub 저장소 하나를 포트폴리오 README와 두 개의 맵(`process`, `structure`)으로 만들고, 적대적 리뷰를 거쳐 GitHub Pages에 배포. 소스를 공개할 수 없으면 문서 전용 저장소를 생성 | 나머지 두 스킬, markmap MCP, `gh` |

`analysis-md-writer` → `analysis-md-markmap` 순서로 사용하며, `portfolio-readme`는 두 스킬을 내부적으로 사용합니다.

스킬 본문은 영어로 되어 있고, 생성되는 문서는 사용자가 쓰는 언어로 작성됩니다(구조 마커는 영어 유지). 분석 형식은 **version 2**(`analysis_format: 2`)이며, 이전 한국어 마커로 작성된 문서는 `analysis-md-writer`로 다시 생성해야 합니다.

## 저장소 구조

```
analysis-skills/
├── README.md
├── opencode.json                  로컬 스킬 경로 설정 (./skills)
├── tests/test_integration.py      analysis -> markmap -> structure map -> style gate
├── tools/check_docs.py            스킬 간 정합성 검사
└── skills/
    ├── analysis-md-writer/
    │   ├── SKILL.md
    │   ├── references/format.md   형식 계약 (markmap 쪽과 동일 사본)
    │   ├── scripts/check_analysis_md.py
    │   ├── templates/analysis-template.md
    │   └── tests/test_checker.py
    ├── analysis-md-markmap/
    │   ├── SKILL.md
    │   ├── references/format.md
    │   ├── scripts/prepare_mindmap_md.py
    │   ├── scripts/verify_mindmap_counts.py
    │   └── tests/test_markmap.py
    └── portfolio-readme/
        ├── SKILL.md
        ├── references/            pipeline, map-rules, lessons, writing-guide, verification,
        │                          review-prompts, disclosure-rules, github-ops,
        │                          interviewer-questions, update-mode
        ├── templates/             README-public, README-showcase, process-map, structure-map,
        │                          facts-ledger, forbidden.txt, pending.md, sections.json
        ├── scripts/               run_gates, check_style, check_ledger, check_forbidden,
        │                          check_public_leak, check_portfolio_repo, git_facts,
        │                          markmap_tree, build_structure_map, checks/
        └── tests/test_rules.py
```

## 설치

스킬은 `SKILL.md`가 들어 있는 폴더이며, 두 도구 모두 이 폴더를 자동으로 탐색합니다.

```bash
git clone <this repository URL> analysis-skills
```

### Claude Code (전역)

`~/.claude/skills/<name>/`에서 읽습니다.

```bash
mkdir -p ~/.claude/skills
cp -r analysis-skills/skills/analysis-md-writer  ~/.claude/skills/
cp -r analysis-skills/skills/analysis-md-markmap ~/.claude/skills/
cp -r analysis-skills/skills/portfolio-readme    ~/.claude/skills/
```

개발 중에는 심볼릭 링크(또는 Windows junction)로 연결할 수 있습니다.

```bash
# macOS / Linux
mkdir -p ~/.claude/skills
ln -s "$PWD/analysis-skills/skills/analysis-md-writer"  ~/.claude/skills/analysis-md-writer
ln -s "$PWD/analysis-skills/skills/analysis-md-markmap" ~/.claude/skills/analysis-md-markmap
ln -s "$PWD/analysis-skills/skills/portfolio-readme"    ~/.claude/skills/portfolio-readme
```

```powershell
# Windows (PowerShell, junction은 관리자 권한 불필요)
$repo = "C:\path\to\analysis-skills\skills"
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
New-Item -ItemType Junction -Path "$HOME\.claude\skills\analysis-md-writer"  -Target "$repo\analysis-md-writer"
New-Item -ItemType Junction -Path "$HOME\.claude\skills\analysis-md-markmap" -Target "$repo\analysis-md-markmap"
New-Item -ItemType Junction -Path "$HOME\.claude\skills\portfolio-readme"    -Target "$repo\portfolio-readme"
```

junction 제거는 `cmd /c rmdir <path>`로 합니다. `Remove-Item -Recurse`는 저장소 원본을 삭제할 수 있습니다. `portfolio-readme`는 다른 두 스킬을 형제 폴더로 찾으므로 세 스킬을 같은 위치에 설치해야 합니다.

### opencode

| 범위 | 경로 |
| --- | --- |
| 프로젝트 | `<project>/.opencode/skills/<name>/SKILL.md` |
| 전역 | `~/.config/opencode/skills/<name>/SKILL.md` |
| 전역 (Claude 호환) | `~/.claude/skills/<name>/SKILL.md` |

이 저장소의 `opencode.json`은 `skills.paths`를 `./skills`로 지정하므로, 프로젝트 로컬 범위에서는 복사/링크 없이 바로 사용할 수 있습니다. 프로젝트 폴더에서 확인:

```bash
opencode debug skill
```

`location`이 이 저장소의 `skills/...`를 가리키면 로컬 범위가 활성화된 것입니다. `opencode.json`은 시작 시 한 번 읽으므로 변경 후 TUI를 재시작합니다.

opencode 전용 전역 경로:

```bash
mkdir -p ~/.config/opencode/skills
cp -r analysis-skills/skills/analysis-md-writer  ~/.config/opencode/skills/
cp -r analysis-skills/skills/analysis-md-markmap ~/.config/opencode/skills/
cp -r analysis-skills/skills/portfolio-readme    ~/.config/opencode/skills/
```

스킬이 permission에 막히면 로드되지 않습니다. `permission.skill`이 `analysis-md-*`와 `portfolio-readme`를 허용하는지 확인합니다.

### markmap-dev MCP 서버

`analysis-md-markmap`은 npm 패키지 `@jinzcdev/markmap-mcp-server`를 MCP 서버로 사용합니다.

```bash
npm install -g @jinzcdev/markmap-mcp-server
```

Claude Code:

```bash
claude mcp add --transport stdio markmap-dev -- npx -y @jinzcdev/markmap-mcp-server
claude mcp list   # markmap-dev should show connected
```

opencode는 `opencode.jsonc`의 `mcp`에 같은 서버를 등록합니다.

```jsonc
"mcp": {
  "markmap": {
    "type": "local",
    "command": ["npx", "-y", "@jinzcdev/markmap-mcp-server"],
    "environment": {
      "MARKMAP_DIR": "C:\\Users\\<user>\\.markmap-mcp",
      "MARKMAP_OPEN": "never",
      "MARKMAP_RETURN_MODE": "path",
      "MARKMAP_QUALITY": "enforce"
    }
  }
}
```

도구 이름은 런타임에 따라 다릅니다(Claude Code: `mcp__markmap__markdown_to_mindmap` 또는 `mcp__markmap-dev__markdown_to_mindmap`, opencode: `markmap_markdown_to_mindmap`). 런타임이 나열하는 이름을 사용합니다.

## 사용법

### 분석 문서 작성

```
/analysis-md-writer <target-path>
```

1. 대상 경로(절대 경로), 선택 근거, 출력 경로를 제시하고 확인을 받습니다.
2. 기본 출력은 `<target root>/agent-guidance/<target-name>-analysis.md`이며 `agent-guidance/` 폴더가 없으면 생성합니다.
3. 모든 파일을 끝까지 읽고 core/details로 분류해 `templates/analysis-template.md`를 채웁니다.
4. 구조 검사기를 실행합니다.

```bash
python skills/analysis-md-writer/scripts/check_analysis_md.py <analysis.md> [inventory.txt] [--json out.json]
```

### 마인드맵 변환

```
/analysis-md-markmap <analysis.md>
```

1. 입력 형식(`analysis_format: 2`)과 `### File:` 경로 존재·단일 루트를 검증합니다.
2. `prepare_mindmap_md.py`로 변환하고 원문 텍스트를 그대로 유지합니다.
3. 라벨을 다듬은 뒤 `markdown_to_mindmap`으로 HTML을 생성합니다.
4. `verify_mindmap_counts.py`로 파일별 core/paragraph/detail 개수를 원본과 대조합니다.

```bash
python skills/analysis-md-markmap/scripts/prepare_mindmap_md.py <input.md> <temp folder>/<name>-mindmap.md
python skills/analysis-md-markmap/scripts/verify_mindmap_counts.py <analysis.md> <converted.md> [--json out.json]
```

HTML은 MCP 서버가 반환한 출력 폴더에 저장됩니다.

### 포트폴리오 README

```
/portfolio-readme https://github.com/<owner>/<repo>
```

저장소, 소스 공개 가능 여부, 프로젝트 가치 한 줄, 비공개 주제, AI 도구 사용 공개 여부를 확인한 뒤 다음 중 하나로 진행합니다.

| 공개 가능 여부 | 결과 |
| --- | --- |
| 공개 가능 | 기존 README를 다시 쓰고 기본 브랜치에 push |
| 공개 불가 | 소스는 읽기만 하고, 문서 전용 저장소(기본 public)를 생성하며 소스 유출을 먼저 검사 |

두 모드 모두 README와 맵 페이지 두 개(`docs/markmap/process.html`, `docs/markmap/structure.html`)를 만들며 GitHub Pages로 제공합니다. 맵 이름에는 독자 역할(interviewer, new teammate 등)을 쓰지 않습니다. 맵 이미지와 Mermaid는 커밋하지 않습니다.

push 전에 기계 게이트(style, ledger, forbidden, leak, repository)와 독립 리뷰어 4명의 리뷰를 통과해야 하며, 프로젝트에 테스트가 있으면 임시 환경에서 다시 실행합니다. push와 저장소 생성은 확인을 한 번 받은 뒤에만 수행합니다.

인터뷰가 필요한 빈칸(동기, 기술 선택 이유, 성과 수치)은 비워 두고 `./portfolio-readme/<repo>/pending.md`에 정리합니다. 작업 폴더는 update mode가 다시 읽으므로 유지합니다.

## 검사 및 테스트

```bash
# 단위 테스트
python -m unittest discover -s skills/analysis-md-writer/tests -v
python -m unittest discover -s skills/analysis-md-markmap/tests -v
python -m unittest discover -s skills/portfolio-readme/tests -v
python -m unittest discover -s tests -v

# 스킬 간 정합성 검사
python tools/check_docs.py

# 포트폴리오 문서 게이트
python skills/portfolio-readme/scripts/run_gates.py README.md maps/process.md maps/structure.md \
  --ledger <work folder>/facts-ledger.md \
  --forbidden <work folder>/forbidden.txt \
  --mode public
```

`run_gates.py`는 style·노드 형태 → facts ledger → 금지 주제 순서로 검사하고 첫 실패에서 멈춥니다.

## 요구사항 및 주의사항

- **공통**: Python 3, `git`. `portfolio-readme`는 `gh`(로그인됨), 형제 스킬 `analysis-md-writer`·`analysis-md-markmap`, markmap MCP 서버, 서브에이전트 도구가 필요합니다. 배포 후 브라우저 확인에는 `bsk` CLI와 데몬이 필요하며, 건너뛰면 보고에 명시해야 합니다.
- **markmap**: HTML은 CDN에서 d3와 markmap을 불러오므로 열람에 네트워크가 필요합니다. MCP 서버가 없으면 HTML을 직접 만들지 말고 연결을 요청해야 합니다.
- **형식 계약**: `skills/analysis-md-writer/references/format.md`와 `skills/analysis-md-markmap/references/format.md`는 동일해야 하며, `tools/check_docs.py`가 불일치를 실패 처리합니다. 문서는 `analysis_format: 2`가 필수입니다.
- **노드 규칙**: 맵 노드 규칙은 `skills/portfolio-readme/references/map-rules.md`가 단일 출처이며, 다른 문서는 이를 재서술하지 않고 참조합니다. 단계 참조는 `[[step:<id>]]` 형식을 쓰고 정의되지 않은 id는 `tools/check_docs.py`가 실패 처리합니다.
- **README 섹션 id**: `skills/portfolio-readme/templates/sections.json`을 두 README 템플릿과 `check_portfolio_repo.py`가 함께 읽습니다.
- **`check_docs.py`와 한글**: `tools/check_docs.py`는 skill 파일·README·tests·tools에 한글(`[\uac00-\ud7a3]`)이 없어야 한다고 검사합니다. 현재 이 README는 한국어로 작성되어 있어 해당 검사에서 non-English 항목으로 보고됩니다.
- **스크립트 경로**: 스킬 스크립트는 항상 스킬 폴더 기준(`<skill folder>/scripts/...`)으로 실행하며 홈 디렉터리를 하드코딩하지 않습니다.
- **커밋 제외**: `runs/`, `__pycache__/`, `*.pyc`는 `.gitignore`에 포함되어 커밋하지 않습니다.
- **제한**: `analysis-md-writer`는 큰 프로젝트에서 오래 걸리므로 파일이 많으면 작업을 나눠 병렬로 처리합니다. 개수 검증은 개수만 비교하므로 라벨 수정 후 원문과 대조해야 합니다. `check_public_leak.py`는 문자열 기반이므로 비공개 프로젝트 결과는 push 전에 직접 읽어야 합니다. `check_style.py`는 스타일 신호를 세는 도구이므로 수치만으로 문장을 판단하지 않습니다.
