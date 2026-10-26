---
title: {{Document title — must reveal the target and the range. If you covered only part of it, say which part}}
description: {{One line — target, source file count, core/detail split}}
analysis_format: 2
target_root: {{absolute path of the target root}}
---

# {{Target name}} — {{purpose}}

{{Intro, 1–3 paragraphs: which files of which target, in which unit, with which criteria. Absolute path prefix. One line on how core and detail were split. How the reader should use the document.}}

---

## {{1}}. {{Stage or layer name}} — {{one-line role}}

{{Optional: 2–3 sentences on what this stage controls overall. If the target has no stages, drop this block and the `## ` stage headings, and start each file with `## ` instead.}}

### File: `{{absolute path of the source file}}` ({{line count}} lines)
**Role:** {{What this file does in the target, in 2–4 sentences. For a short file, say "all of it is core"}}

**Core — what you must know**

#### "{{Item heading — source identifier or section title verbatim}}" (lines {{A–B}})

{{Paragraph 1: what this item does. Include a short quotation of at most five lines when useful.}}

{{Paragraph 2: why it is designed this way. Name a simpler alternative and say why this is better.}}

{{Paragraph 3: how it fits other files or stages. Name them concretely.}}

{{Paragraph 4: what happens without this rule. One short scenario.}}

<details>
<summary>Details (lower priority — expand)</summary>

- **{{Detail label}} (lines {{X–Y}}):** {{What it is in 1–3 sentences, and why it is detail (internal implementation / repeated boilerplate / reference table / already covered as core)}}
- **{{Next detail label}} (lines {{X–Y}}):** {{Description}}

</details>

---

### File: `{{absolute path of the next source file}}` ({{line count}} lines)
**Role:** {{...}}

**Core — what you must know**

#### "{{Next item}}" (lines {{A–B}})

{{Paragraph 1}}

{{Paragraph 2}}

<details>
<summary>Details (lower priority — expand)</summary>

- **{{Detail label}} (lines {{X–Y}}):** {{Description}}

</details>

---

## {{2}}. {{Next stage name}} — {{role}}

{{... repeat the same structure ...}}

---

## Closing principle ({{source location of the highest-level principle}})

```
{{Verbatim quotation of the source principle}}
```

{{How this principle ties the earlier stages together, in 2–3 paragraphs}}
