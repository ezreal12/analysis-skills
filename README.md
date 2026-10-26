# analysis-skills

Three agent skills that turn a project into a readable analysis, an interactive mind map, and a portfolio README with GitHub Pages. The same files work in Claude Code and opencode.

| Skill | What it does | Requires |
| --- | --- | --- |
| `analysis-md-writer` | Reads every file of a target project and writes an analysis Markdown with, per file, a **Core — what you must know** paragraph section and collapsed **Details** toggles. | Nothing |
| `analysis-md-markmap` | Converts that analysis document into interactive markmap HTML through the markmap-dev MCP server. | markmap-dev MCP server, Node.js |
| `portfolio-readme` | Turns one GitHub repository into a portfolio README plus two maps (process and structure), runs adversarial review, and publishes to GitHub Pages. When the source cannot be public, it builds a documentation-only repository instead. | The other two skills, markmap MCP, `gh` |

`analysis-md-writer` and `analysis-md-markmap` are normally used in that order. `portfolio-readme` uses both internally.

All skill content is English. Generated documents are written in the language the user writes in; the structural markers stay English.

The analysis format is **version 2** (`analysis_format: 2`). Documents written with the earlier Korean markers must be regenerated with `analysis-md-writer`.

## Layout

```
analysis-skills/
├── README.md
├── tests/test_integration.py      analysis -> markmap -> structure map -> style gate
├── tools/check_docs.py            cross-skill consistency checks
└── skills/
    ├── analysis-md-writer/
    │   ├── SKILL.md
    │   ├── references/format.md   format contract (identical copy in markmap)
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
        ├── SKILL.md               rules, inputs, work folder, pipeline table
        ├── references/
        │   ├── pipeline.md        the 16 steps and their commands
        │   ├── map-rules.md       the five node rules (single source)
        │   ├── lessons.md         why the rules exist
        │   ├── writing-guide.md   structure, evidence, style, public-text bans
        │   ├── verification.md    review procedure and gates
        │   ├── review-prompts.md  reviewer prompts A to E
        │   ├── disclosure-rules.md
        │   ├── github-ops.md
        │   ├── interviewer-questions.md
        │   └── update-mode.md
        ├── templates/
        │   ├── sections.json      README section ids per mode
        │   ├── README-public.md
        │   ├── README-showcase.md
        │   ├── process-map.md
        │   ├── structure-map.md   one template, mode blocks
        │   ├── facts-ledger.md
        │   ├── forbidden.txt
        │   └── pending.md
        ├── scripts/
        │   ├── checks/            shared patterns and style logic
        │   ├── run_gates.py       style, ledger, forbidden in one order
        │   ├── check_style.py
        │   ├── check_ledger.py
        │   ├── check_forbidden.py
        │   ├── check_public_leak.py
        │   ├── check_portfolio_repo.py
        │   ├── git_facts.py
        │   ├── markmap_tree.py
        │   └── build_structure_map.py
        └── tests/test_rules.py
```

## Install

A skill is a folder with a `SKILL.md`; both tools discover it.

### Clone

```bash
git clone <this repository URL> analysis-skills
```

### Claude Code (global)

Claude Code reads `~/.claude/skills/<name>/` in every project.

**Copy (simplest)**

```bash
mkdir -p ~/.claude/skills
cp -r analysis-skills/skills/analysis-md-writer  ~/.claude/skills/
cp -r analysis-skills/skills/analysis-md-markmap ~/.claude/skills/
cp -r analysis-skills/skills/portfolio-readme    ~/.claude/skills/
```

**Link (edits show up immediately; recommended while developing skills)**

macOS / Linux:

```bash
mkdir -p ~/.claude/skills
ln -s "$PWD/analysis-skills/skills/analysis-md-writer"  ~/.claude/skills/analysis-md-writer
ln -s "$PWD/analysis-skills/skills/analysis-md-markmap" ~/.claude/skills/analysis-md-markmap
ln -s "$PWD/analysis-skills/skills/portfolio-readme"    ~/.claude/skills/portfolio-readme
```

Windows (PowerShell, junctions do not need admin rights):

```powershell
$repo = "C:\path\to\analysis-skills\skills"
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
New-Item -ItemType Junction -Path "$HOME\.claude\skills\analysis-md-writer"  -Target "$repo\analysis-md-writer"
New-Item -ItemType Junction -Path "$HOME\.claude\skills\analysis-md-markmap" -Target "$repo\analysis-md-markmap"
New-Item -ItemType Junction -Path "$HOME\.claude\skills\portfolio-readme"    -Target "$repo\portfolio-readme"
```

> Remove a junction with `cmd /c rmdir <path>`. `Remove-Item -Recurse` can delete the repository originals.

`portfolio-readme` expects the other two skills as sibling folders. Install all three in the same place.

### opencode

opencode reads:

| Scope | Path |
| --- | --- |
| Project | `<project>/.opencode/skills/<name>/SKILL.md` |
| Global | `~/.config/opencode/skills/<name>/SKILL.md` |
| Global (Claude compatible) | `~/.claude/skills/<name>/SKILL.md` |

**Local scope (this repository only).** Put `opencode.json` at the project root and point `skills.paths` at `skills/`; no copying or linking is needed.

```json
{
  "$schema": "https://opencode.ai/config.json",
  "skills": { "paths": ["./skills"] }
}
```

Check from the project folder:

```bash
opencode debug skill
```

If `location` points at this repository's `skills/...`, the local scope is active. Run the same command in another folder and the three skills should be absent; otherwise a global junction is still installed. Remove it with `cmd /c rmdir "%USERPROFILE%\.claude\skills\<name>"`. `opencode.json` is read once at startup; restart the TUI after changing it.

If Claude Code is already installed, opencode reads `~/.claude/skills/` as well.

For the opencode-only global path:

```bash
mkdir -p ~/.config/opencode/skills
cp -r analysis-skills/skills/analysis-md-writer  ~/.config/opencode/skills/
cp -r analysis-skills/skills/analysis-md-markmap ~/.config/opencode/skills/
cp -r analysis-skills/skills/portfolio-readme    ~/.config/opencode/skills/
```

If skills are blocked by permissions, they are not loaded. Check that `permission.skill` allows `analysis-md-*` and `portfolio-readme`.

## markmap-dev MCP server

`analysis-md-markmap` hands map generation to an MCP server: npm package `@jinzcdev/markmap-mcp-server`.

```bash
npm install -g @jinzcdev/markmap-mcp-server
```

Claude Code:

```bash
claude mcp add --transport stdio markmap-dev -- npx -y @jinzcdev/markmap-mcp-server
claude mcp list   # markmap-dev should show connected
```

opencode registers the same server under `mcp` in `opencode.jsonc`. The output directory (`MARKMAP_DIR`) and quality mode (`MARKMAP_QUALITY`) can be set there.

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

> The exact key names depend on the opencode version. If the server reports a different tool name, use the name the runtime lists (`markmap_markdown_to_mindmap` in opencode).

## Usage

### Analysis document

```
Read every file in C:\...\my-project and write a core/details analysis md.
```

```
/analysis-md-writer C:\...\my-project
```

The skill:

1. Fixes the target, the analysis unit, and the output path. The default output is `<target>/agent-guidance/<name>-analysis.md`; the folder is created if missing.
2. States the absolute target path, the evidence for it, and the output path, and waits for confirmation before reading files.
3. Reads every file to the end, then classifies content into core and details.
4. Fills `templates/analysis-template.md`.
5. Runs the structural checker.

Run the checker directly:

```bash
python skills/analysis-md-writer/scripts/check_analysis_md.py <analysis.md> [inventory.txt] [--json out.json]
```

### Mind map

```
Turn <analysis.md>, written in analysis-md-writer format, into a markmap.
```

```
/analysis-md-markmap <analysis.md>
```

The skill:

1. Validates the input format and that every file path exists under one root.
2. Converts with `prepare_mindmap_md.py`, keeping source text verbatim.
3. Shortens labels that read badly.
4. Generates HTML with `markdown_to_mindmap`.
5. Verifies counts against the source with `verify_mindmap_counts.py`.

```bash
python skills/analysis-md-markmap/scripts/verify_mindmap_counts.py <analysis.md> <converted.md> [--json out.json]
```

The HTML lands in the MCP output directory. Open it in a browser.

### Portfolio README

```
Turn https://github.com/<owner>/<repo> into a portfolio README. The source can be public.
```

```
/portfolio-readme https://github.com/<owner>/<repo>
```

The skill asks for the repository, whether the source can be public, the project's value in one sentence, content that must not be published, and whether to disclose AI tool use.

| Visibility | Result |
| --- | --- |
| Public | Rewrites the README and pushes to the default branch. |
| Not public | Reads the source only and creates a documentation-only repository (public by default), checking for leaked source first. |

Both modes produce a README and two map pages (`docs/markmap/process.html`, `docs/markmap/structure.html`) served by GitHub Pages. Map names never use a reader role. No map images or Mermaid.

Before pushing, the draft passes machine gates (style, ledger, forbidden topics, leak, repository) and four independent reviewers. One round takes 8 to 15 minutes. Tests are re-run in a temporary environment when the project has them. Push and repository creation happen only after one confirmation.

Blanks that need an interview (motivation, why a technology was chosen, outcome numbers) stay empty and are listed in `./portfolio-readme/<repo>/pending.md`. Keep the work folder: update mode re-reads it.

### opencode

The same requests work. The agent loads the skill through its `skill` tool. To name it explicitly:

```
Use the analysis-md-markmap skill to turn <analysis.md> into a mind map.
```

## Gates and tests

```bash
# every unit test
python -m unittest discover -s skills/analysis-md-writer/tests -v
python -m unittest discover -s skills/analysis-md-markmap/tests -v
python -m unittest discover -s skills/portfolio-readme/tests -v
python -m unittest discover -s tests -v

# cross-skill consistency: no Hangul, step references, format copies, templates
python tools/check_docs.py

# one gate for the portfolio documents
python skills/portfolio-readme/scripts/run_gates.py README.md maps/process.md maps/structure.md \
  --ledger <work folder>/facts-ledger.md \
  --forbidden <work folder>/forbidden.txt \
  --mode public
```

`run_gates.py` runs style and node shape, then the facts ledger, then forbidden topics, in that order, and stops at the first failure.

## Development notes

- The canonical analysis format lives in `skills/analysis-md-writer/references/format.md`; `analysis-md-markmap/references/format.md` must stay identical. `tools/check_docs.py` fails when they differ.
- Node rules live only in `references/map-rules.md`. `SKILL.md`, the templates, `writing-guide.md`, `verification.md`, and `review-prompts.md` point there instead of restating them.
- Steps are referred to as `[[step:<id>]]`. `tools/check_docs.py` fails on an undefined reference, so renumbering cannot silently break a reference.
- README section ids live in `templates/sections.json`. Both README templates and `check_portfolio_repo.py` read them, and the consistency check compares the templates with the JSON.
- Session logs and `__pycache__` are ignored and must not be added to a skill folder.
- Script paths are resolved from the skill folder (`<skill folder>/scripts/...`), never from a home directory.

## Limits

- `analysis-md-writer` takes a long time on large projects. Split the work across subagents when many files are involved.
- Count verification compares counts only. After editing labels, spot-check the wording against the source.
- Map HTML loads d3 and markmap from a CDN, so viewing it needs network access.
- `check_public_leak.py` matches strings. Read the result of a non-public project before pushing.
- `check_style.py` counts style signals. Never judge a sentence from a single metric; use it with the reviewers' judgment.
- `check_ledger.py --numbers` only warns about numbers absent from the ledger. Judge every warning.
