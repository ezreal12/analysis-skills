---
name: analysis-md-writer
description: Use when you need a file-by-file analysis Markdown document for any project, including code, configuration, documentation, or binaries, with a "Core" paragraph section and collapsed detail toggles per file. Triggers include "write an analysis md", "core and detail breakdown", "source walkthrough document", or naming this skill. Markmap conversion belongs to analysis-md-markmap.
---

# Analysis Markdown Writer

This skill reads **every file** of the target project and writes a document a human can actually learn from. The output follows `templates/analysis-template.md` and the format contract in `references/format.md`. The template is a skeleton to fill in, not an example to imitate.

## When not to use

- One-line questions or a single function explanation (just answer them).
- The user wants a table, a report, or a mind map instead of Markdown. A mind map is `analysis-md-markmap`.

## Procedure

### 1. Fix the scope and the analysis unit

#### 1-1. Target path

If the user named a path, that is the target. Otherwise use the first of these that is settled:

1. The file, folder, or repository the user pointed at.
2. The session working directory.
3. If the user offered several candidates, ask the user to pick one.

**Never target:**

- The folder this skill lives in, or the repository above it.
- A path that appears only as an example in a skill or a README.
- A different repository sitting next to the target in the same workspace.
- A folder left over from earlier work.

For a git repository, the target root is the path returned by `git -C <target> rev-parse --show-toplevel`. Otherwise the target folder itself is the root. **The location of this skill is never an input to this decision.**

#### 1-2. Output path and analysis unit

- Write to `<target root>/agent-guidance/<target-name>-analysis.md`. **Create `agent-guidance/` if it does not exist.** Never fall back to writing in the repository root: an analysis file there is easy to commit by accident.
- Choose the **analysis unit**: the grouping used for stages (steps, layers, modules, flows). Fit it to the target. For example: a web app → routing, state, rendering; a library → public API, internals, tests; a document set → chapters. If the unit is unclear, ask once; if there is no answer, group by directory structure.
- Follow the language the user writes in. Keep identifiers and quotations verbatim.

#### 1-3. State the evidence and get confirmation

Tell the user these three things and wait for confirmation. **Do not read files before confirmation.**

- The target path (absolute).
- Why that path: what you actually checked (the user named it, the session working directory, a git remote).
- The output file path.

Reading files against a guessed target throws away all of that work. Move to step 2 only after confirmation.

### 2. Build the full inventory

- List every file in scope and count its lines (`wc -l` or equivalent).
- This list is the document's **checklist**. When the document is done, compare against it file by file.
- If a file does not fit in one read (roughly 300+ lines), use `offset`/`limit` and read it **to the end**. Never write from the first part only.
- If the whole target is large (roughly 3,000+ lines), split the inventory by unit and give each unit to a subagent **in parallel** (at most 4 at a time). If your runtime has no subagent tool, work sequentially and say so in the report. Give each worker its own output file: `<output folder>/parts/<two-digit number>-<unit>-analysis.md`. Pass this skill's rules and the template to every worker. Concatenate in numeric order at the end and compare the result with the inventory.
- **Never cross the boundary.** Paths in the inventory stay under the target root fixed in 1-1. Do not read sibling repositories, this skill's repository, or earlier outputs. To exclude anything inside the root, get confirmation in 1-3 first.
- **Build paths with path operations.** Use `Path(...).resolve()`, `Path.relative_to()`, or `os.path.relpath()`. Never build a path by slicing a fixed offset or counting prefix characters.
- **Treat empty output as a failed lookup.** An empty listing means "the lookup failed", not "there are no files". Retry once another way, then tell the user and name the last successful lookup.
- **Compare counts.** The number of files in the listing must equal the number actually read. If they differ, say which are missing and why.

### 3. Classify each file — core vs detail

Split the content of each file into two groups.

**Core (written in the body)**

- Rules, contracts, types, schemas, key functions, and key sections defined by that unit.
- Public interfaces other files consume.
- Sentences the source stresses or repeats.
- Anything that makes the rest impossible to understand.

**Details (written inside a `<details>` toggle)**

- Internal helpers, boilerplate, repeated table rows (for example dozens of items).
- Reference tables, configuration lists, error strings, examples.
- Implementation detail of something already covered as core.
- History notes, or procedures needed only in one situation.

**Coverage rule:** every important part of the source must land in **either** core or details. Content you read but placed nowhere is missing content. Do not "omit" details; move them to details.

### 4. Write core items (the most important part)

Each core item is **one heading plus several paragraphs**. Do not compress it to a one-line summary or a single bullet.

- **Heading:** use the source identifier or section title verbatim, followed by the source line range in parentheses.
- **Paragraphs, grouped by purpose** (2 to 6, separated by blank lines):
  1. What it does — include a short quotation of at most five lines when useful.
  2. Why it was designed this way — compare with a simpler alternative.
  3. How it fits other files or stages — name them.
  4. What breaks without it — one short scenario.
- **One to three sentences per paragraph.** Do not pack several topics into one paragraph.
- **Expand jargon** (idempotent, discriminated union, canonical hash) in parentheses the first time it appears.
- **Keep source identifiers and quotations verbatim.** Do not translate or paraphrase them.
- **Always keep line references** in the form `(lines 12–34)` so a reader can jump to the source.
- Write in an explanatory voice. No report-style bullet dumps.

### 5. Write detail items

- Each detail entry is a **bold label + line range + one to three sentences**.
- In those sentences say (a) what it is and (b) why it is detail rather than core.
- Do not stretch one detail entry over many sentences. If it needs more, promote it to core.

### 6. Document structure and headings

- The front matter `title` and the intro must state **exactly the range covered**. Do not say "all stages" when you covered part of them, and do not say "stages 1–4" when you covered everything. Add `analysis_format: 2` and `target_root: <absolute target root>`.
- Order: stage heading → file heading → role → core → details → `---`.
- Use the exact markers from `references/format.md`.
- File headings use the **absolute path**.
- Each file's `Role` is two to four sentences. For a short file, say "all of it is core" and skip the details block.

### 7. Validate before saving (required)

- **Structure and coverage:** run `python <skill folder>/scripts/check_analysis_md.py <document.md> [inventory.txt]`. Put the step-2 file paths in the inventory, one per line. The checker validates the front matter, `Role` and `<details>` per file, core paragraph counts, that cited absolute paths exist and share one root, and inventory coverage and counts.
- **Item counts:** count core and detail items per source file yourself and compare with the document. If two separate bullets or sections were merged into one item, split them.
- **Title range:** check that the title and intro match the real range.
- **Line numbers:** sample a few and confirm they point at the cited content.
- A passing script does not prove the content is correct. Meaning-level errors the script cannot see must be read and checked. Never report "verified" for something you did not check.
- **What the checker does not do:** it only checks that absolute paths in backticks exist. Relative paths, sliced paths, and paths outside the target root are your responsibility.

### 8. Report

- Give the saved path, files analysed, core item count, and detail item count.
- State what you found and fixed during validation, and any limitation that remains.
- State the target path and the evidence for it.
- Mark anything unread, undecidable, or unanswered by the skill as `Unverified — <reason>` in both the document and the report.

## Unverified items

- Anything unread, undecidable, or unanswerable inside the target stays in the document as `Unverified — <reason>`. Do not delete it and do not fill it with guesses.
- Use "not stated in the source" only when you actually checked. Never write that you verified something you did not.
- When a lookup failed, write the failure and the last successful lookup.

## Do not

- Write from a partial read of a file.
- Compress a core item into a single bullet.
- Merge several detail entries into one node or bullet (this shrinks the node count when the document is converted to a mind map).
- Fill gaps with guesses. Write `Unverified — <reason>` instead.
- Pad with generalities unrelated to the target.
- Force terminology from another project onto this one.
- Treat this skill's folder or another repository as the target.
- Start reading files before stating the evidence and getting confirmation.
- Build paths by slicing fixed offsets.
- Write the analysis file into the repository root.

## References

- Format contract: `references/format.md`
- Template: `templates/analysis-template.md`
- Checker: `scripts/check_analysis_md.py` — validates structure, path existence and root, inventory coverage, and counts.
  Usage: `python scripts/check_analysis_md.py <document.md> [inventory.txt] [--json out.json]`
