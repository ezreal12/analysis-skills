# Writing guide

Read this before writing the README and the maps. Following only the structure templates produces text that reads as machine-written. This guide defines what an interviewer must learn in 5 to 10 minutes and how to make every claim concrete and checkable.

## Evidence and limits

This guide comes from research done in October 2026: 14 hiring-perspective articles, 10 analyses of AI-sounding prose, 18 examples of strong READMEs and technical writing (15 read closely), and 4 evidence standards for research projects, 46 unique sources in total.

- No quantitative study of interviewers was found. Only practices repeated across blogs, hiring posts, and community accounts were kept. Length guidance ("3 to 5 screens") is inferred from ADR and design-doc norms.
- Quantitative evidence for AI-sounding prose relies heavily on vendor self-reports and one Korean corpus. One signal is not evidence; only several together mean something.
- People are bad at detecting AI text. The goal is not to evade detection but to write **concrete, verifiable prose**. Numbers, values, dates, and real error strings make most signals disappear structurally.
- Vocabulary and dash habits change with model generations. The concreteness rules (1–25) do not.

## Readers

- 1-minute read: the first screen only. What was done, why it was hard, and how far it got must be answered.
- 5 to 10 minute read: the body just before an interview. Decisions, blockers, and limits become interview questions.
- Assume the interviewer can open the code. A claim that contradicts the code destroys trust immediately.
- Good interview questions are usually "where did it fail" and "what would you do differently". Leading with limits and failures gives you control of the conversation.

## A. Structure and the first screen

1. The first screen answers four questions: what was done, why it was hard, scope (what you owned), and how it was verified. Put them in one question/answer table.
2. The title is the project's **value sentence**. Product and game names go in the body. The value sentence cannot be derived from code or commits, so confirm it in `[[step:input]]`.
3. The introduction sentence describes "what, under which constraint, with what", not the stack.
4. Titles answer a reader's question. Never use: What I did, Overview, Key features, Expected impact, Conclusion, Summary, Wrap-up. No emoji and no colon subtitle ("X: Y").
5. No conclusion section that repeats earlier text. End with "what is still unknown and the limits", terminology, and the disclosure notice.
6. An optimistic sentence on the first screen ("it works") needs a limit on the same screen. A limit far below the fold makes the first impression false.
7. Keep evidence one click from every claim (public mode: a blob link).
8. Define terminology where it is first used. A glossary only at the end arrives too late.

## B. Decisions, blockers, difficulty

9. For each of 3 to 5 major decisions, one paragraph: chosen option, alternative, why the alternative was rejected, and the accepted downside. Do not repeat the same frame ("the cost is...") for every decision. Do not dress minor choices up as decisions.
10. Difficulty is a constraint, not an adjective: missing data, unavailable data, input size, time.
11. Describe 1 to 4 blockers with real values: hypothesis, attempt, observed value (time, count, error, size), cause, fix, re-check. At least three values. Remove weak cases such as environment inconvenience or tool learning.
12. State what you deliberately did not do, with the reason.
13. Decisions and diagnoses are assertions; generalizations are hedged. When you want to delete "maybe", find evidence or delete the sentence.

## C. Numbers, results, evidence

14. Every number carries its unit, denominator, and measurement method in the same sentence, or once at the top when it applies document-wide. Do not append "(commit basis)" to every number.
15. **Never mix counting units.** Static counts vs run results, modules vs bundles, per-set vs total. If a sum does not match the denominator, units are mixed somewhere.
16. **Never use circular evidence as primary evidence.** If a server returns captured responses verbatim, agreement with the capture proves the implementation, not the behavior. Say in the same sentence that it is not independent verification.
17. Comparing your implementation with the original code by your own code is only "catching mistakes while porting". Say so.
18. A comparison needs a baseline: target name, version, conditions. Never call an unmeasured difference "negligible".
19. Without user or revenue metrics, use at least three of: match rate against ground truth, test count and coverage, reproduction steps, failure-case analysis, evidence links, completed-scope list.
20. For tests, state the count and what they do and do not guarantee.
21. **Re-run what can be re-run**, and state date and environment. "I did not re-run it" is an excuse, not honesty. If the environment cannot run, say why once (`references/verification.md`).
22. Collect everything you could not verify in one place. If there is no video, screenshot, or log in the repository, say so.
23. Include a status table: for each range, whether ground truth exists, which environment was checked, and what was not observed ("not observed"). State once whether "checked" means manual action or log inspection, and whether test values were used.

## D. Contribution and honesty

24. Separate what you built from what you reused in a table. Do not list tools you did not use; a tool list with no role reads as posturing.
25. Prove contribution with artifacts and decisions, not line counts. Do not use line counts. A large volume in a short period makes the text raise its own question.
26. If a tool is the subject, state when it arrived, what it changed, and what it did not. If the title names the tool but the evidence is only inspection, lower the title.
27. **Disclosure of AI tool use is the user's decision.** Ask in `[[step:input]]` and show the co-author trailer counts from `facts.md`. If not disclosed, never write sole-authorship claims ("I built it myself", "I verified it myself", "on my own"). Not saying something is different from lying. Commit co-author trailers are public records and follow the same decision. Warn the user that interviewers may ask about scale and speed.
28. **Do not stay silent about excluded content; disclose it.** Example: "I used a modified build; the modification is not covered here." Silence makes readers believe it did not exist. Never write a contradicting sentence ("I did not touch the client").
29. Do not dress small work up as large work.

## E. Style

`scripts/check_style.py` counts these. Never judge by one metric; record counts before and after.

30. Bold-label bullets (`- **label**: text`) at most 5 per document, and never 3 in a row. Long explanations become prose or a table with column names.
31. Bullets and tables only for parallel data. Reasons and causality are sentences.
32. Do not habitually use three-item lists. The content decides the item count.
33. Negation pairs ("not A but B", "beyond simple A") at most once per document. Pivot sentences ("the key is") zero or one. Do not create a new one while fixing.
34. No promotional adjectives (robust, seamless, powerful, innovative, comprehensive, effective, cutting-edge). Replace them with a measured value.
35. No closing formulas ("ultimately it all leads to", "it is time to", "the implications are significant") and no empty balance sentence ("there are also limitations") without content. A limit starts with a concrete fact.
36. At most one em dash per paragraph. No emoji or check marks. At most two parenthetical asides per paragraph.
37. Do not repeat the same sentence ending four times in a row, and do not start three paragraphs with the same connective. Vary paragraph length and openings.
38. Do not personify technology ("the design proves"). The actor is a component or a person.
39. Do not repeat the same disclaimer in several places. Say it once, in the right place.
40. A human trace comes from real events only (an assumption held at the time, a reason something was wrong). Do not manufacture emotion or humility.
41. Fix translationese only when it repeats.

## F. Maps

42. **The name is a question.** Never use a reader role ("interviewer perspective", "new teammate view") in a name or link text. File names are `process.html` and `structure.html`.
43. Labels are short phrases around 60 characters, and the label states the conclusion so the first screen (two levels) shows the result and the limits. Do not list category names only.
44. Details use tables, numbered lists, or bullets. No paragraphs and no repeated `**label**: text` lines.
45. The first section of each map is "how to read this" or "result and limits at a glance". Show what does not work in the first section.
46. The structure map defines terminology before first use and separates two meanings of one word. If evidence notation is introduced, use it in the body.
47. The structure map is done when 30 reader scenarios are answered, not when a node count is hit (`references/verification.md`).
48. Never write the same content three times across the README and the two maps. One place carries the detail; the others carry one line and a location.
49. The hardest part must be the deepest. If the branch with the most children is a side tool, the map's center of gravity is wrong.
50. Translate internal working vocabulary into the reader's language.

## G. Public and showcase modes

- Public mode attaches evidence as blob links, with line numbers pinned to the analysed commit.
- Showcase mode uses no file or function names, no code, and no source repository links. Explain concepts and decision rules instead. For tool lists (decompiler, hooking, rooting) or ordered descriptions that could read as a bypass, ask the user about legal risk first.
- Both modes apply the same rules above.

## H. Error types seen in real runs

| Type | Example | Prevention |
|---|---|---|
| Mixed units | "a to b of N bundles matched": N counted path bundles, a to b were per-set replay results | rule 15, facts ledger |
| Wrong index | Counted the tool's introduction point as commits at the branch tip; the real index was earlier | re-count with a command, record the command in the ledger |
| Circular evidence | A server returning the capture verbatim "matched the capture", used as the first-screen evidence | rule 16 |
| False assertion | "The client was not touched" while a modified build was used | rule 28 |
| Excuse instead of work | "Tests were not re-run" on the first screen; running them took under 2 minutes | rule 21 |
| Filled with inference | Wrote system composition, term definitions, and configuration timing that were not in the material | rule 13 |
| Forbidden story returned | Kept the same failure story but removed the month name | `forbidden.txt` and `check_forbidden.py` |
| Same value, different places | Fixed one file and left the old value elsewhere | facts ledger |
| Reader persona exposed | "Interviewer perspective" in a map name and link text | rule 42 |
| Weak case diluted the strong one | An environment inconvenience sat beside the key case | rule 11 |

## I. Sentence patterns worth borrowing

- State the applicability limit first ("this structure assumes a single user").
- Admit what was not checked in one sentence.
- Name the comparison target ("about 7% faster than PyTorch Nightly").
- Pair what works with what does not ("Why shouldn't I use...", "does not").
- Attribute failure to the system, not a person; in retrospectives, attribute your own bad assumption with concrete values.
- Without metrics, use period and scale as facts, artifact counts, reproduction steps, and baselines.

## J. Map depth

The normative rules are R1–R5 in `references/map-rules.md`. This section covers only how to write the detail.

**Leaf detail template** (meaning, value, example, evidence; no bold-label line):

```
- Input
  > - Meaning: what the termination report means. It is the request body for combat-end handling.
  > - Value: one of three combat type codes and two stage fields.
  > - Example: dungeon types use `D`. {{a number or real value}}
  > - Evidence: "Combat flow" section
```

A number, backticked value, or link must appear in the value or example line. If unknown, write `Unverified`. Use only publishable values; otherwise describe the format.

**Internal-node detail template** (two lines; no `Below:` list):

```
- Input and output
  > - Groups: what combat receives and returns.
  > - Key: one input, one output. {{the most important fact}}
```

**Five kinds of leaf information:** a measured value (value, unit, denominator, method), a condition or order, a location (file, log line, screen, range), a decision (chosen, alternative, why rejected), and a limit (what does not work, what was not checked).

**Four follow-up questions:** readers ask what, why, how much, and how you would know if it were wrong. Every section needs leaves that answer all four. If evidence is missing, keep the leaf as a limit that says `Unverified` rather than deleting it.

**Same value in several leaves:** write it in detail once and point to it elsewhere (rule 48).

## K. Content filter

The normative filter is in `references/map-rules.md`. Examples of what it removes:

| Type | Example | Why |
|---|---|---|
| Implementation listing | One line per file: "this function takes a value and returns another" | A new teammate needs the role and the contract; an interviewer will not ask |
| Tool usage steps | Install order, screen clicks, feature tours, environment inconvenience | Does not lead to a result; inconvenience is a weak case |
| Operational vocabulary | Internal names, work-method wording, time or session references | Translate to the reader's language or remove |
| Restatement | A README sentence rewritten as map nodes | Do not write the same content three times |
| Empty praise | "managed systematically", "used various methods" | Nothing to judge; replace with a number or a name |
| One-child chain | A branch with one child | Split only when there are two or more children |
| Depth padding | A child created to restore a depth number | Depth is a result |
| Item inflation | A second item that restates the first | Information, not item count, is the bar |

After removing a node, re-check the parent's child count and the remaining detail's item count.

## L. Public-text bans

Public text means the README, both maps, and anything committed to the public repository. It applies to labels, details, link text, and table cells. `check_style.py` catches internal citations and file names in map sources; other categories need human review.

| Category (lesson) | Do not write | Write instead |
|---|---|---|
| Internal citations (15) | analysis note numbers and lines, re-run logs, work logs, learning notes, lesson numbers, commit-message quotations | Describe the verified behavior in concepts and decision rules; in public mode attach a blob link |
| Development identifiers (16) | file names and extensions, paths, function names, commands, error identifiers, configuration keys, domain fragments, addresses, test account identifiers, secrets, tool and library versions, package names, cheat terms | Role and decision rule. Example: "configuration is read once at startup" |
| AI-related wording (17) | AI, LLM, model (AI sense), agent, MCP, tool-call descriptions, fake evidence IDs, evidence grades. Non-AI "model" is allowed | What a person did and decided. Disclosure is the user's decision (`[[step:input]]` item 7) |
| Operational vocabulary (18) | "request", "acknowledged", "rule promotion", work-log tone. Technical uses such as HTTP request are allowed | The reader's language; remove it if meaning is lost |
| History numbers (22) | commit counts, hashes, commit titles, "the Nth commit" | One line per date: what became true. Example: "input validation was completed and failure cases reproduced" (fake example) |

## M. Bypass descriptions

Public text must not read as instructions for evading a check or protection.

- No steps for skipping a check, avoiding a signature, or changing DNS, host names, or ports.
- State a limit in one sentence only. Example: "signature verification is not yet effective." Do not expand it into a method.
- Do not describe client modification as a method. If it is out of scope, write "the modification is not covered by this map" in one sentence.
- A user's forbidden topics typically include AI collaboration disclosure, bypassing encryption through client configuration, a failure story from a specific period, and a copyright sentence. Never mention the period, not even as "the period this map does not cover".
- For risky descriptions, use section G and `references/disclosure-rules.md` section 7, and ask the user first.

## N. Numbers, units, unverified

- **Attach unit and method (lesson 23).** A number reads with its unit and measurement method in the same sentence. Different units get different names. Match rounding to the source: if the source says "about 30", do not write 30.4.
- **Take numbers from the ledger only (lessons 10, 11).** Record measurement conditions with the value. Never promote an intermediate value to a final one.
- **Write `Unverified` (lesson 24).** An unconfirmed claim is `Unverified` or removed. Example: "deployment date: unverified". Many `Unverified` marks are acceptable. Record them in `pending.md`.
- **Resolve source conflicts with the more direct source (lesson 40).** Prefer the record closer to the raw data, mark the other `Unverified`, and record which source you chose in the ledger.
