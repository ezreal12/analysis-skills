# Map rules

Single source for the five node rules, the content filter, and the generated-branch exemption. `SKILL.md`, the templates, `references/writing-guide.md`, `references/verification.md`, and `references/review-prompts.md` point here instead of restating the rules.

## The five node rules

All five are errors in `check_style.py`.

**R1. No one-child nodes.** A node has zero children or at least two. When a child is the only one, move its label and detail into the parent's detail and promote the grandchild to the parent's child. Apply the same check recursively.

**R2. No chain inside a detail.** Do not write `- **A**: **B**: text`. Write one label line, then a list of content items under it.

**R3. Item counts.** A leaf detail has at least three concrete items; an internal-node detail has at least two. An item is a list item, a table data row, or a numbered step. A one-line or one-item detail fails. Choose the structure that fits the content: table, list, or steps. Never write prose.

**R4. Every node has its own detail.** Leaves and internal nodes. The detail sits directly under the bullet. A leaf detail has at least 40 letters or digits. Do not pad to reach the length.

Internal-node detail is exactly these two lines:

```
> - Groups: <the question this branch answers, one sentence>
> - Key: <the single most important fact in this branch>
```

**R5. A leaf detail carries a reference phrase and a concrete value.** A reference phrase is `"<section>" section`, `「...」`, or a link. A concrete value is a digit, a backticked code value, or a link. A leaf without either is an error. If the fact cannot be verified, write `Unverified`; that counts as a value but must not be used to avoid work. If the leaf has no evidence, remove it.

**Navigation-only references are errors:** `map location:`, `in the same section`, `item 'Y' under section "X"`. Point at a README section or table, or at a different map section that actually states the fact.

**Disguised child listing is an error:** using `Groups:` or `Key:` to list children (`items below`, `groups the branches`, `three branches below`).

**Depth is a result.** Depth appears only where a branch has two or more evidence-backed children. Removing one-child nodes can reduce maximum depth; that is correct. Never create a child to raise the number. `check_style.py` reports depth as a count only.

## Content filter

Every node and sentence must satisfy at least one:

- **Interviewer interest:** a decision and its alternative, a failure with values, a limit, a number with a baseline, scope taken and not taken.
- **New-teammate necessity:** run conditions, promises that break when changed, traps, terminology, test scope, log types.

Ask: "Without this node, can an interviewer not answer a question, and can a new teammate not run, change, or debug?" If both answers are no, remove it. If a shorter node carries the same content, merge it.

Decision items the user is asked about pass the same filter. Do not ask about an item that fails it.

## Facts

- Every number and claim comes from the facts ledger. Never write a number that is not in the ledger. To add one, add it to the ledger first with the command that produced it.
- A claim that cannot be verified is `Unverified` or removed, never guessed.
- The same value appears in one place in detail; other places point to it.

## Public text

The banned categories (internal citations, development identifiers, AI-related wording, operational vocabulary, history numbers, bypass descriptions) are listed in `references/writing-guide.md` sections L and M and enforced by `check_style.py` public-text patterns. This applies to labels, details, link text, and table cells of every public document.

## Markmap writing

- Labels are short phrases or conclusion clauses, around 60 characters. Put explanation, evidence, and numbers in the detail.
- Make the label state the conclusion, so the first screen (two levels) shows the result and the limits.
- Detail uses tables, numbered lists, or bullets. Separate blocks with a blank `>` line. Do not use bold-label lines inside a detail.
- Public mode: attach evidence as `https://github.com/<o>/<r>/blob/<analyzed_commit>/<path>#L10-L20`, or a commit link.
- Showcase mode: never link to the source repository.

## Generated branch exemption

`analysis-md-markmap` output merged by `build_structure_map.py` is wrapped in:

```
<!-- portfolio-readme:generated-start -->
...
<!-- portfolio-readme:generated-end -->
```

Inside that region:

- R1 through R5 are **not enforced**. The branch is a faithful copy of the analysis; its shape follows the source, not the map rules.
- Public-text rules **are enforced**.
- Never edit the generated branch by hand. Edit the analysis document and regenerate.

Everything outside the region follows all rules.

## Checker vocabulary

`check_style.py` reports these count keys. Docs and reviewers use the same names.

| Key | Meaning |
|---|---|
| `one_child_nodes` | nodes with exactly one child (R1) |
| `nodes_without_detail` | nodes with no `>` block (R4) |
| `leaf_detail_under_3` | leaf details with fewer than three items (R3) |
| `internal_detail_under_2` | internal details with fewer than two items (R3) |
| `thin_leaf_detail` | leaf details under 40 letters or digits (R4) |
| `leaves_without_reference` | leaves with no reference phrase (R5) |
| `leaves_without_concrete_value` | leaves with no concrete value and no `Unverified` (R5) |
| `unverified_leaves` | leaves that say `Unverified` (allowed, reported) |
| `detail_one_child_links` | 1:1 chains inside a detail (R2) |
| `child_list_lines` | `> - Below:` style child listings |
| `navigation_only_refs` | location-only references |
| `disguised_child_listing` | child listing hidden in `Groups:` or `Key:` |
| `max_bullet_depth` | measured depth (never a gate) |
