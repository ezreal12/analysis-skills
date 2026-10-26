---
name: analysis-md-markmap
description: Use when an analysis Markdown document in analysis-md-writer format (per-file "Core" paragraphs plus collapsed "Details" toggles) must become an interactive markmap HTML through the markmap-dev MCP server. Triggers include "make a markmap", "turn this analysis into a mind map", "markmap", or naming this skill. Writing the analysis document belongs to analysis-md-writer.
---

# Analysis Markdown → Markmap

This skill converts an **existing** analysis document into a mind map. It never rewrites or shortens content: source sentences stay verbatim, only the layout changes.

## Prerequisites

- A `markmap-dev` MCP server must be connected. The tool name depends on the runtime: Claude Code exposes `mcp__markmap__markdown_to_mindmap` or `mcp__markmap-dev__markdown_to_mindmap`; opencode exposes `markmap_markdown_to_mindmap`. Use whatever the runtime lists.
- If no server is available, stop and say a connection is required. Never hand-build the HTML.
- The input must follow `references/format.md` (v2): `### File:`, `#### ` core items, `**Core — what you must know**`, `<details>` blocks. If it does not, stop and tell the user.
- **Check the input's target.** Every `### File:` path must exist and they must share one root. If a path is missing or two projects are mixed, stop.
- **Resolve scripts from this skill's folder.** Use `<skill folder>/scripts/...`, where `<skill folder>` is the folder holding this `SKILL.md`. Never hardcode a home directory. Check that the script exists before running it.

## Node rules (user requirement — do not break)

1. One core item = one parent node.
2. One paragraph of a core item = one child node. Never merge or drop paragraphs.
3. Each child node's detail (`>`) holds the full paragraph text.
4. Details go under a `- Details (lower priority — expand)` branch, one node per detail entry, in the same shape.
5. A file node's detail holds the full absolute path and the role paragraphs.
6. Items distinct in the source stay distinct nodes. Never merge to hit a count.

## Procedure

### 1. Validate the input

- Read the input and confirm the format markers.
- If `analysis-md-writer` is installed as a sibling skill, you may run its checker first: `python <sibling>/scripts/check_analysis_md.py <input.md>`. Skip only when that skill is absent.
- Never modify the source document.
- Confirm every `### File:` path exists.
- **Never compare truncated path prefixes.** The converted file keeps only the basename, so compare the absolute paths in the source's `### File:` lines and the `**Path**` details in the converted file as full strings.
- If two files share a basename, resolve which path each node maps to by hand.

### 2. Convert

```
python <skill folder>/scripts/prepare_mindmap_md.py <input.md> <temp folder>/<name>-mindmap.md
```

- Keep the temporary file outside the target project (system temp or a session scratch folder).
- The converter also fixes the front matter and keeps the title and description.
- If the output is empty or has zero file sections, treat it as an error. Find the cause before continuing.

### 3. Polish labels

- The automatic label is the first sentence, cut at 40 characters. Replace awkward labels with a short noun phrase.
- Shorten labels over 60 characters. Move the removed meaning into the node's `>` detail; never delete it.
- While editing labels, never add, merge, or remove nodes.

### 4. Check the title

- Confirm the front matter `title` and `description` match the document's real range. Fix them when they do not.

### 5. Generate the map

- Call `markdown_to_mindmap`:
  - `inputPath`: absolute path of the converted file (the document is large; do not pass it inline).
  - `filename`: `markmap-<name>`.
  - `format`: `html`.
- Report the returned `htmlFilePath`.

### 6. Handle quality failures

- On `quality_check_failed`, read `problems` and `how_to_fix`, fix the Markdown, and call again.
  - `prose-details`: a detail is a prose paragraph. Re-run the converter or rewrite that detail as list items.
  - `heavyLabels`: a label is too long. Shorten it in step 3.
- Use `skipQualityCheck` only when the user explicitly asks for a conversion without details. Never use it to dodge the check.

### 7. Verify counts (required)

```
python <skill folder>/scripts/verify_mindmap_counts.py <source analysis.md> <converted.md> [--json out.json]
```

- Core items, paragraphs, and detail entries must match the source per file. The script prints `OK: all counts match.` on success.
- On a mismatch, find the cause, fix, convert again, and re-check. Do not report before seeing `OK`.
- Counts are keyed by basename, so duplicate basenames are ambiguous. Check node positions by hand for such projects.
- Counts alone can pass when a paragraph was replaced by different text. Spot-check the labels you edited against the source.

### 8. Report

- Give the output HTML path, the node count (`quality.nodes`), and the verification result.
- Mention any temporary file or test artifact left behind.

## Notes

- The wrapper labels `- Core — what you must know` and `- Details (lower priority — expand)` are markers the verifier searches for. Do not change them.
- The output file is stored in the MCP server's output directory, which the server returns. Do not assume a fixed machine path; if you must mention a default, say "the server's default output folder".
- If the tool's `hints` mention checkboxes, ignore them: this document type has no action items. If the source really contains a checklist, consider `- [ ]` / `- [x]`.
- This conversion cannot tell whether the source analysis is about the right project. If the target is wrong, the counts still match and the map is still wrong. Never skip the path check in step 1.
- The HTML loads d3 and markmap from a CDN, so viewing it needs network access.
- `portfolio-readme` may wrap this output as a generated branch. That branch is exempt from node-shape rules but not from public-text rules.

## References

- Format contract: `references/format.md`
- Converter: `scripts/prepare_mindmap_md.py`
- Count verifier: `scripts/verify_mindmap_counts.py`
