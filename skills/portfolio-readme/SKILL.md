---
name: portfolio-readme
description: Use when turning one GitHub repository into a portfolio README with two interactive markmaps (process and structure) and a GitHub Pages deployment. Triggers include "make a portfolio README", "turn this repo into a portfolio", "add mind maps to my README", "publish this project without the source", or naming this skill. Interview Q&A belongs to portfolio-interview; a plain analysis document belongs to analysis-md-writer; a map-only conversion belongs to analysis-md-markmap.
---

# Portfolio README

Turns one GitHub repository into a portfolio: a README a technical interviewer can absorb in 5 to 10 minutes, a process map, a structure map, and a Pages deployment. Quality is defined as: no one-child nodes, every node has its own detail, leaves carry at least three concrete items, every claim has evidence, numbers match the facts ledger, and the result passes machine gates plus adversarial review.

## Inputs and outputs

| Input | Content | When missing |
|---|---|---|
| Target repository | Code repository or material folder, treated as read-only | Do not start |
| Analysis document | `analysis-md-writer` output (per-file core and details); the material for the structure map | Create it in `[[step:facts]]` |
| Facts ledger | The only source for numbers and claims (`templates/facts-ledger.md`) | Create it in `[[step:facts]]` |
| Map questions | Process: "what did you try to find out, how, and how far did you verify it?" Structure: "how do I work in this project?" | You cannot title or shape the maps |
| Forbidden topics | What must not be published (`forbidden.txt`) | Ask in `[[step:input]]` |
| Markmap MCP | The `markdown_to_mindmap` tool must be connected | Stop and ask for a connection |
| Deployment target | The repository and account that will serve Pages | Ask in `[[step:input]]` |
| Browser check | `bsk` CLI (browser-skill) and its daemon | If skipped, say so in `[[step:report]]` |

| Output | Location | Purpose |
|---|---|---|
| Process map source | `<work folder>/maps/process.md` | Input to the markmap MCP |
| Structure map source | `<work folder>/maps/structure.md` | Input to the markmap MCP |
| Two map pages | `docs/markmap/process.html`, `docs/markmap/structure.html` | Served by Pages |
| README | Target repository root | First document an interviewer or new teammate reads |
| Review record | `<work folder>/review/` | Reviewer verdicts, closure table, counts, browser record |

Two maps, named by the question they answer. Never use a reader role (interviewer, new teammate) in a map name or link text. Repositories made by earlier versions use `interviewer.html` and `onboarding.html`; the checkers accept both pairs.

**Out of scope:** interview questions and demo videos. This skill writes only what code, commit history, and analysis documents can support. Blanks that need an interview (motivation, why a technology was chosen, outcome numbers) stay empty and go to `<work folder>/pending.md`. When the user later provides portfolio-interview output or a demo video, fill those blanks through `references/update-mode.md`.

## Agreed rules

These rules come from the user. Do not replace them with something that looks better; ask first.

1. **Maps are markmap HTML served by GitHub Pages only.** The README links to Pages. Never commit PNG, SVG, or JPG copies, map source Markdown, or Mermaid diagrams. Static images are unreadable for large maps, and multiple copies drift apart.
2. **Public repository:** edit the existing README and push to the default branch without a pull request.
3. **Non-public repository:** read the source only. Create a new repository from an empty folder (public by default) that explains how the system works without source code. The bar is what a company publishes in a showcase, talk, or paper (`references/disclosure-rules.md`).
4. **Never change a repository's visibility (public/private) without the user's instruction.** This applies to both the existing and the new repository.
5. **One repository per run.** If several are given, process them one at a time.
6. **Do not push to a public repository before the gates pass.** The order is checks, adversarial review, user confirmation, push (`[[step:review]]` through `[[step:push]]`).
7. **Do not publish what the user excluded, and do not lie.** Where the excluded content changes a reader's understanding, say "this document does not cover X". Do not use softer wording to hide reality. If the user chose not to disclose AI tool use, never claim sole authorship ("I built it myself", "I verified it myself").
8. **Re-run what can be re-run.** If tests exist, run them and report the result. "I did not re-run it" is an excuse, not honesty (`references/verification.md`).
9. **Define each value once.** Numbers and claims live in the facts ledger; every document uses those values.

## When not to use

- Interview questions and answer polishing → `portfolio-interview`.
- Only the analysis document → `analysis-md-writer`.
- Only converting an existing analysis document to a map → `analysis-md-markmap`.

## Prerequisites

- `gh` (logged in), `git`, Python 3.
- **Markmap MCP server.** The tool name depends on the runtime: Claude Code exposes `mcp__markmap__markdown_to_mindmap` or `mcp__markmap-dev__markdown_to_mindmap`; opencode exposes `markmap_markdown_to_mindmap`. Use whatever the runtime lists. If no server is available, stop and ask for a connection. Never hand-build the HTML.
- **Sibling skills** `analysis-md-writer` and `analysis-md-markmap`, normally at `<skill folder>/../analysis-md-writer`. Check that they exist and say so if they do not.
- **A subagent tool** (Agent, Task, or equivalent) for analysis, fragment authoring, fragment checks, and the four reviewers. Without it, run the same work sequentially and report "ran sequentially". If even sequential review is impossible, tell the user and hand over `references/review-prompts.md`. Never skip review silently.
- **`bsk` CLI** (browser-skill) for the post-deploy browser check. Its daemon must be running.
- **`scripts/markmap_tree.py`** (`unwrap`, `flatten`, `stats`, `assemble`) for fragment handling. If it is missing, stop before `[[step:fragment-checks]]`.
- Everything under `scripts/` is resolved from this skill's folder: `<skill folder>/scripts/...`. Never hardcode a home directory.

## Work folder

Keep intermediate artifacts outside the target repository. The default is `<current folder>/portfolio-readme/<repo>/`. If the current folder is inside the target repository, create it one level above. Announce the chosen location in one line.

```
portfolio-readme/<repo>/
├── state.json          mode, repo, account, Pages URL, analysed commit and branch
├── source/             original clone; the work copy in public mode, read-only in showcase mode
├── branch-view/        (optional) read-only worktree of the analysed branch
├── showcase/           (showcase mode) work folder for the new repository
├── analysis/           analysis-md-writer output, inventory, test re-run log
├── facts.md            git_facts.py output
├── facts-ledger.md     the only source for numbers and claims
├── forbidden.txt       topics the user excluded (regular expressions)
├── maps/               process.md, structure.md
│   └── fragments/      H2 fragments and their unwrapped copies
├── review/             reviewer reports, closure table, style-counts.md, browser-check.md
├── readme-original.md  (public mode) README before the rewrite
├── denylist.txt        (showcase mode) names that must not be published
├── coverage.md         (showcase mode) source component to map node coverage
└── pending.md          blanks that need an interview or a user decision
```

**Why this folder stays outside the repository:** analysis documents and map sources would violate rule 1 if committed, and in showcase mode they would publish source excerpts. Update mode also re-reads the map sources here, so tell the user not to delete it.

`state.json`:

```json
{
  "mode": "public | showcase",
  "source_repo": "owner/name",
  "analyzed_commit": "<sha of the analysed branch>",
  "source_branch": "<analysed branch>",
  "target_repo": "owner/name",
  "target_branch": "main",
  "gh_account": "<account used for writes>",
  "pages_url": "https://owner.github.io/name/",
  "map_pages": ["process.html", "structure.html"],
  "me": ["<commit identity pattern>"],
  "disclosure": {"ai_use": "disclosed | not_disclosed", "forbidden": "forbidden.txt"},
  "verification": {"rounds": 1, "blockers_open": 0},
  "created": "YYYY-MM-DD",
  "updated": "YYYY-MM-DD",
  "applied": {"interview": null, "video": null}
}
```

## Pipeline

The detailed procedure lives in `references/pipeline.md`. Each step has a stable slug; documents refer to `[[step:<id>]]`, never to a step number.

| Slug | Work | Main output |
|---|---|---|
| `[[step:mode]]` | Detect the mode | `state.json` |
| `[[step:input]]` | Collect and confirm inputs | `state.json`, `forbidden.txt` |
| `[[step:source]]` | Clone and check the account | `source/` |
| `[[step:facts]]` | Collect facts, run analysis, re-run tests | `facts.md`, `analysis/`, `facts-ledger.md` |
| `[[step:fragments]]` | Write map fragments | `maps/fragments/*.md` |
| `[[step:fragment-checks]]` | Unwrap and check each fragment | `*.unwrapped.md`, `review/style-counts.md` |
| `[[step:assemble]]` | Assemble and run whole-document checks | `maps/process.md`, `maps/structure.md` |
| `[[step:readme]]` | Write the README | `README.md` |
| `[[step:review]]` | Adversarial review | `review/` reports and closure table |
| `[[step:revise]]` | Fix findings and re-verify | updated closure table |
| `[[step:html]]` | Generate map HTML | `htmlFilePath` |
| `[[step:copy-html]]` | Copy the pages and add `.nojekyll` | `docs/markmap/*.html` |
| `[[step:leak]]` | Leak check (showcase mode) | zero errors |
| `[[step:repo]]` | Repository check | zero errors |
| `[[step:push]]` | Confirm, commit, push | commit hash |
| `[[step:pages]]` | Enable Pages and check in a browser | `review/browser-check.md` |
| `[[step:report]]` | Report | final answer |

A failing gate returns to its own step. Never skip forward.

## Parallel work

1. Use parallel subagents when the tool exists, for `[[step:facts]]`, `[[step:fragments]]`, `[[step:fragment-checks]]`, and `[[step:review]]`.
2. At most four workers at once. Start the next piece as soon as one finishes.
3. Ownership is per file: one worker per file. Parallel workers write only their own output and read shared inputs (ledger, guide branch, fragment plan) read-only.
4. Pass the rules to each worker: this `SKILL.md`, the relevant reference, and the input paths.
5. If a tool returns text instead of writing files, the caller saves it and verifies existence and line count. Do not call it done without that check.
6. Retry failures per item, not the whole batch. Record failures and reasons in a table.
7. These stages are strictly sequential: writing the ledger (`[[step:facts]]`), assembling fragments (`[[step:assemble]]`), writing the README (`[[step:readme]]`), and `[[step:revise]]` through `[[step:report]]`.

## Writing principles

Sentence-level rules live in `references/writing-guide.md`. Node-shape rules live in `references/map-rules.md`; that file is the single source and the templates point to it.

- **Write only what is verified.** Every claim needs code, commit, or document evidence. When a sentence starts to sound smooth but unsupported, find the evidence or delete the sentence. Unknown facts are `Unverified`.
- **Separate team outcomes from your contribution.** Describe contribution by artifacts and decisions, never by commit counts.
- **Leave interview material empty.** Motivation, alternatives, how the problem was narrowed, outcome numbers, and "what I would do differently" go to `pending.md`. A reason written in a commit message or code comment counts as evidence.
- **Keep identifiers verbatim** in public mode, except identifiers banned by the public-text rules.
- **Write in the language the user writes in.** Move passages from an older README verbatim, in their original language.
- **Length:** 5 to 10 minutes of reading. Depth belongs to the maps.
- **Every node and sentence passes the content filter** in `references/map-rules.md`.

## Do not

- Guess repository visibility or the project's value.
- Commit map images, map sources, or Mermaid diagrams.
- Build the map HTML by hand, or dodge the quality check with `skipQualityCheck`.
- Use a reader role in a map name or link text.
- Change repository visibility or an existing Pages configuration without instruction.
- Write to the source repository in showcase mode, or create the new repository by cloning or forking the original.
- Leak anything in showcase mode, or push before the gates pass.
- Put analysis or work files inside the target repository.
- Fill blanks with guesses or leave unfinished wording in a public artifact.
- Skip adversarial review, or tell reviewers your conclusions.
- Report completion after machine checks only, without re-verifying the revised text.
- Use commit counts, hashes, or titles as evidence (see `references/lessons.md` L22).
- Switch the `gh` account and forget to switch back.

## References

| File | Read when | Contents |
|---|---|---|
| `references/pipeline.md` | Start of work | The 16 steps, commands, gates, failure handling |
| `references/map-rules.md` | Before writing fragments | The five node rules, content filter, generated-branch exemption |
| `references/lessons.md` | Before writing fragments | All 42 lessons with their reasons |
| `references/writing-guide.md` | `[[step:fragments]]` to `[[step:readme]]` | Structure, evidence, honesty, style, map depth, public-text bans |
| `references/interviewer-questions.md` | `[[step:facts]]` to `[[step:fragments]]` | Eight interviewer categories and what can be written without an interview |
| `references/verification.md` | Test re-run and `[[step:review]]` to `[[step:revise]]` | Review procedure, reader scenarios, gates |
| `references/review-prompts.md` | `[[step:review]]` | Five reviewer prompts |
| `references/disclosure-rules.md` | `[[step:input]]` and `[[step:leak]]` | Disclosure bar, denylist, leak handling |
| `references/github-ops.md` | `[[step:source]]`, `[[step:push]]`, `[[step:pages]]` | Account switching, clone, permissions, repo creation, Pages |
| `references/update-mode.md` | When applying interview output or a video | Update mode |
| `templates/` | Each writing step | Two READMEs, two map skeletons, ledger, forbidden list, pending list |
| `scripts/run_gates.py` | `[[step:assemble]]` | One gate for maps, ledger, forbidden list, README |
| `scripts/check_style.py` | `[[step:fragment-checks]]`, `[[step:assemble]]` | Node shape, prose counts, public-text patterns |
| `scripts/check_ledger.py` | `[[step:assemble]]` | Numbers and claims across documents |
| `scripts/check_forbidden.py` | `[[step:assemble]]` | Excluded topics |
| `scripts/check_public_leak.py` | `[[step:leak]]` | Leak detection for showcase mode |
| `scripts/check_portfolio_repo.py` | `[[step:repo]]` | Section markers, links, placeholders, local paths |
| `scripts/git_facts.py` | `[[step:facts]]` | Commit facts, leading branches, co-author trailers |
| `scripts/markmap_tree.py` | `[[step:fragment-checks]]`, `[[step:assemble]]` | `unwrap`, `flatten`, `stats`, `assemble` |
| `scripts/build_structure_map.py` | `[[step:fragments]]` (public mode) | Merge the guide and the generated file branch |
| `bsk` | `[[step:pages]]` | Browser check after deployment |
