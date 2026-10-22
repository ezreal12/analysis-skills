# analysis-skills

프로젝트 분석 결과를 Markdown과 마인드맵으로 정리하는 두 개의 에이전트 스킬입니다. Claude Code와 opencode에서 같은 파일을 사용합니다.

| 스킬 | 하는 일 | 필요한 것 |
| --- | --- | --- |
| `analysis-md-writer` | 프로젝트의 모든 파일을 읽고, 파일별로 **핵심 — 꼭 알아야 할 내용**(문단 설명)과 **세부 내용**(접힌 토글)으로 나눈 분석 문서를 씁니다. | 없음 |
| `analysis-md-markmap` | 위 형식의 분석 문서를 **markmap-dev MCP 서버**로 인터랙티브 마인드맵 HTML로 바꿉니다. | markmap-dev MCP 서버, Node.js |

두 스킬은 순서대로 쓰는 것이 기본입니다. 먼저 `analysis-md-writer`로 문서를 만들고, 그다음 `analysis-md-markmap`으로 마인드맵을 만듭니다.

```
analysis-skills/
├── README.md
└── skills/
    ├── analysis-md-writer/
    │   ├── SKILL.md
    │   ├── scripts/check_analysis_md.py
    │   └── templates/analysis-template.md
    └── analysis-md-markmap/
        ├── SKILL.md
        └── scripts/
            ├── prepare_mindmap_md.py
            └── verify_mindmap_counts.py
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
```

**방법 B — 링크 (저장소에서 고친 내용이 바로 반영됨, 스킬을 개발할 때 권장)**

macOS / Linux:

```bash
mkdir -p ~/.claude/skills
ln -s "$PWD/analysis-skills/skills/analysis-md-writer"  ~/.claude/skills/analysis-md-writer
ln -s "$PWD/analysis-skills/skills/analysis-md-markmap" ~/.claude/skills/analysis-md-markmap
```

Windows (PowerShell, 관리자 권한 없이 동작하는 정션 사용):

```powershell
$repo = "C:\path\to\analysis-skills\skills"
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
New-Item -ItemType Junction -Path "$HOME\.claude\skills\analysis-md-writer"  -Target "$repo\analysis-md-writer"
New-Item -ItemType Junction -Path "$HOME\.claude\skills\analysis-md-markmap" -Target "$repo\analysis-md-markmap"
```

> 정션을 지울 때는 `cmd /c rmdir <경로>`를 쓰세요. `Remove-Item -Recurse`는 저장소 원본까지 지울 수 있습니다.

설치 확인: Claude Code를 실행한 뒤 `/` 를 입력하면 `analysis-md-writer`, `analysis-md-markmap`이 목록에 보입니다.

### 1-3. opencode

opencode는 다음 경로에서 스킬을 찾습니다.

| 범위 | 경로 |
| --- | --- |
| 프로젝트 전용 | `<프로젝트>/.opencode/skills/<스킬 이름>/SKILL.md` |
| 전역 | `~/.config/opencode/skills/<스킬 이름>/SKILL.md` |
| 전역 (Claude 호환) | `~/.claude/skills/<스킬 이름>/SKILL.md` |

**Claude Code에 이미 설치했다면 추가 작업이 없습니다.** opencode는 `~/.claude/skills/`를 그대로 읽습니다. 이 호환 경로가 꺼져 있지 않은지만 확인하세요 (`opencode.jsonc`에 `claude_code` 관련 스킬 로딩 설정이 있는 경우).

opencode 전용 전역 경로에 따로 두고 싶다면:

```bash
mkdir -p ~/.config/opencode/skills
cp -r analysis-skills/skills/analysis-md-writer  ~/.config/opencode/skills/
cp -r analysis-skills/skills/analysis-md-markmap ~/.config/opencode/skills/
```

스킬 권한이 막혀 있으면 로드되지 않습니다. `opencode.jsonc`의 `permission.skill`에서 `analysis-md-*`가 `allow`인지 확인하세요.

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
2. 모든 파일을 끝까지 읽고 인벤토리를 만듭니다.
3. 파일별로 핵심 항목과 세부 항목을 나눕니다.
4. 템플릿(`templates/analysis-template.md`)을 채워 md를 씁니다.
5. 구조 검사를 실행합니다.

구조 검사를 직접 실행할 수도 있습니다.

```bash
python analysis-md-writer/scripts/check_analysis_md.py <분석.md> [인벤토리.txt]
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
python analysis-md-markmap/scripts/verify_mindmap_counts.py <원본 분석.md> <변환된 md>
```

`OK: all counts match.`가 나와야 완료입니다.

### 3-3. opencode에서 쓰기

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
