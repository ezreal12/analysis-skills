# Lessons

Lessons learned while building map-based portfolios. No project names, product names, or real numbers appear here. Every example value is fake. The normative form of the node rules lives in `references/map-rules.md`; this file explains why they exist.

Read this file before starting and check the relevant number during each gate.

## Depth and structure (1–8)

1. **Measure depth before reporting.** A request to "go deeper" was answered with "expanded", but the measured maximum depth had not changed. Count the maximum depth in the rendered tree and report the before and after values.
2. **The viewer sets the expansion limit.** A markmap viewer opens nodes deeper than `initialExpandLevel` collapsed. The 1–4 level menu is a shortcut, not a cap. Confirm deep nodes are visible by pressing expand-all on the deployed page.
3. **Never create a one-child node.** Split a parent only when it has two or more children. If a child is alone, move its label and detail into the parent and promote its children. Re-check recursively. Normative: R1 in `map-rules.md`.
4. **Never create a one-to-one chain inside a detail.** `- **A**: **B**: text` is the typical mistake. Write one label line, then the content items. Normative: R2.
5. **A detail with content needs concrete items.** Two or more for an internal node, three or more for a leaf. Items are list items, table rows, or numbered steps. A one-line detail fails. A heading node with children may have no detail only when it is part of a generated branch. Normative: R3.
6. **Every leaf has a detail.** A leaf with no evidence is removed and recorded as unverified elsewhere. Normative: R4.
7. **Depth is a result, not a target.** Depth appears only where a branch has two or more evidence-backed children. Removing one-child nodes reduces depth; that is normal. Never invent children to restore a number.
8. **The markmap MCP quality check rejects prose details.** Use lists, tables, label lines, or steps. Labels are short noun phrases under 60 characters. If rejected, rewrite the detail by hand; do not auto-split sentences.

## Map size and fixed values (9–11)

9. **Report the reading load of a large map.** Above 1,000 nodes, expand-all is heavy to read. Report the count and ask the user whether to split the map or lower detail density. Never shrink it unilaterally.
10. **Keep one facts ledger.** Write each number and its measurement conditions (denominator, unit, environment) once, and have every document use only those values. If the same measurement yields different values under different conditions, state the condition in the sentence.
11. **Never promote an intermediate number to a final one.** Re-count from the final artifact or the final log and record the source in the ledger.

## Review verdicts and citations (12–15)

12. **Do not trust a reviewer verdict.** Open the cited line before deleting a "no evidence" finding. Open it for "evidence present" too. A verdict is something to check, not evidence.
13. **Check that a cited line number matches the content.** Partial matches are common. Partial match counts as a mismatch. Pin line numbers to the analysed commit.
14. **Check date, event, and state together at the source.** Do not carry a snapshot from one point in time into a different baseline.
15. **Internal citations stay in the marked-up copy only.** Analysis note numbers, re-run logs, work logs, learning notes, lesson numbers, and commit-message quotations are removed from public text.

## Writing public text (16–22)

16. **No development identifiers in public text.** File names and extensions, paths, function names, commands, error identifiers, configuration keys, domain fragments, addresses, test account identifiers, secrets, tool and library version numbers, package names, and cheat-related terms. Describe the behavior and the decision instead.
17. **No AI-related wording or internal systems.** AI, LLM, model (in the AI sense), agent, MCP, tool-call descriptions, fake evidence IDs, and evidence grades. A non-AI "model" (for example a game's room model) is allowed. Disclosure of AI tool use is the user's decision (see rule 27 in `writing-guide.md`).
18. **No operational vocabulary.** "request", "acknowledged", "rule promotion", and work-log tone. Technical uses such as an HTTP request are allowed. Translate internal wording into the reader's language, or remove it.
19. **No bypass descriptions.** Do not write the steps for skipping a check, avoiding a signature, or changing DNS, host names, or ports to connect. State a limitation in one sentence, without the method.
20. **Do not describe client modification as a method.** If the modification is out of scope, write "this map does not cover the modification" in one sentence.
21. **Follow the user's forbidden topics.** Typical examples: AI collaboration disclosure, bypassing encryption through client configuration, a failure story from a specific period, a copyright sentence. Never mention the period. Do not even write "the period this map does not cover".
22. **No history numbers in public text.** Commit counts, hashes, commit titles, and "the Nth commit". Describe the work as one line per date: what became true.

## Numbers and unverified facts (23–24)

23. **Give every number a unit and a measurement method.** Different units get different names (install size vs transfer size; script entries vs restored sources). Match rounding to the source.
24. **Write `Unverified` or remove an unconfirmed claim.** Never invent. Many `Unverified` marks are acceptable; hiding them is worse.

## Filter and repository (25–26)

25. **Apply the content filter.** Every node and sentence must interest an interviewer or be necessary for a new teammate. Otherwise remove it. A node added to raise a count violates the filter.
26. **Keep public Pages links stable, and refer to maps by link text.** For example "research process map". Renaming a published file breaks shared links; ask first.

## Parallel work and gate order (27–32)

27. **Split parallel work by fragment file.** One file per section, one writer per file, first line `## `.
28. **Check each fragment before assembling.** Match sections by body when titles changed.
29. **Run the gates in this order.** `[[step:fragment-checks]]` → `[[step:assemble]]` → `[[step:review]]` → `[[step:revise]]` → `[[step:html]]` → `[[step:copy-html]]` → `[[step:leak]]` → `[[step:repo]]` → `[[step:push]]` → `[[step:pages]]`. Changing the order changes what is verified (for example, the leak check must include the copied HTML).
30. **Re-verify after fixing.** A revised text goes through review again. Machine checks alone are not completion. If you did not re-verify, say so.
31. **Check in a browser after deployment.** Press expand-all, confirm zero collapsed items, confirm the deepest label is visible, and compare node counts with the local map.
32. **Never compare deployed and local files byte by byte.** Line-ending conversion changes bytes. Compare structure: collapsed count, node count, depth.

## Publishing and updates (33–36)

33. **Get confirmation before publishing.** Stay inside the approved scope. When the scope is ambiguous, ask instead of pushing.
34. **A different account than the repository owner causes a 403.** Switch to the owner, push, switch back, and report it.
35. **Follow the commit rules.** Co-author trailers follow the user's instruction. Never commit private folders or session logs. Add files by path; never `git add -A` and never add a folder.
36. **Keep work records local.** Anything private stays in the work folder outside the repository.

## Reporting and judgment (37–40)

37. **Never report an unmeasured value as measured.** Name what you did not check: final re-verification, production run, browser check.
38. **The docs must not be stronger than the tools.** If a document calls something an error, the checker must emit an error for it. When the tool only warns, say in the document that a person must judge the remaining warning.
39. **The user's selection criteria outrank reviewer findings.** If they conflict, ask the user.
40. **When sources disagree, choose the more direct source.** If two analysis documents report different day counts for the same period, prefer the one closer to the raw record and mark the other `Unverified`.

## Node detail and evidence (41–42)

41. **Every node has its own detail.** A rule that required details only for leaves let parent nodes pass empty; in one measurement 31% of internal nodes had no detail. A leaf detail needs three concrete items (per `map-rules.md`) and 40 or more letters or digits, and a shortfall is an error, not a warning.
42. **A leaf detail carries a reference phrase.** A leaf that only says what it does cannot answer a follow-up. Put `"<section>" section`, `「...」`, or a link in the detail. If no evidence can be found, re-check the content and remove the leaf.
