# Analysis Markdown format (v2)

This is the structural contract shared by `analysis-md-writer`, `analysis-md-markmap`, and `portfolio-readme`. A checker or converter may rely only on the markers below. Prose inside the document follows the language the user writes in; the markers do not change.

## Front matter

```markdown
---
title: <what the document covers, and the range>
description: <one line: target, file count, core/detail split>
analysis_format: 2
target_root: "<absolute path of the target root>"
---
```

## Document skeleton

```markdown
# <Target name> — <purpose>

<intro: 1–3 paragraphs>

---

## 1. <Stage or layer> — <one-line role>

### File: `<absolute path>` (N lines)
**Role:** <2–4 sentences; "all of it is core" for a short file>

**Core — what you must know**

#### "<source heading or identifier>" (lines 12–34)

<paragraph 1: what it does>

<paragraph 2: why it is designed this way>

<paragraph 3: how it fits other files or stages>

<details>
<summary>Details (lower priority — expand)</summary>

- **<label> (lines 5–9):** <1–3 sentences: what it is and why it is detail>

</details>

---

## Closing principle (<source location>)

<how it ties the stages together>
```

## Markers

| Marker | Where | Rule |
|---|---|---|
| `### File: \`<path>\` (N lines)` | once per source file | exactly this form; absolute path |
| `**Role:**` | first line under the file heading | one per file |
| `**Core — what you must know**` | once per file | exactly this text |
| `#### "<heading>" (lines A–B)` | once per core item | heading plus source line range |
| `<details>` … `</details>` | once per file with detail content | may be omitted only when a file is all core |
| `- **<label> (lines X–Y):** <text>` | inside the details block | one detail entry per line |
| `Unverified — <reason>` | anywhere a fact is missing | never replaced by a guess |

## Invariants

- Markers are English. Document prose follows the user's language.
- File paths are absolute and all file sections share one root directory.
- A core item has 2 to 6 explanatory paragraphs.
- Every source file has exactly one section.
- A converter keeps the source text verbatim; it only changes layout.

## Compatibility

- Version 2 only. Documents written with the earlier Korean markers must be regenerated with `analysis-md-writer`.
- `analysis_format: 2` is required; the checker fails without it.
