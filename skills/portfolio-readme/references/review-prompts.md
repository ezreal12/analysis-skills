# Reviewer prompts

Prompts for the reviewers described in `references/verification.md`. Fill `<...>` at run time. Start A to D in parallel in one message; start E alone after fixes. Never tell a reviewer the author's conclusions, hypotheses, or what was already fixed. The target is the final text.

## Common header (prepend to every prompt)

```
You are a reviewer attacking a portfolio document. You do not edit files (read-only).
Do not read the author's intentions charitably. Find where a reader would believe something false or get stuck.
For every finding write (1) the exact quote and line number, (2) what is wrong, (3) one replacement sentence.
Severity is blocker / major / minor.
  blocker: the reader gets the wrong model, a false or unsupported assertion, excluded content, or a first screen that hides a limit
  major: the reader is blocked or can misread; circular evidence; an undefined key term; mixed units; a one-child node; a node without detail; a leaf without evidence
  minor: style, duplication, wording

Criteria (read the files named below, do not rely on memory):
- node shape and detail rules: references/map-rules.md (R1 to R5)
- public-text bans: references/writing-guide.md sections L and M
- content filter: references/map-rules.md
- unverified claims: a claim whose source you did not open is UNSUPPORTED; a number with no source is removed

Read the cited source line yourself. Do not trust a summary or another document.
Write the result to <work folder>/review/<file>.md. Reply with a Korean-free five-line summary and the file path.
You do not know the other reviewers' results. Do not read them.
```

Replace "Korean-free" with the report language the user wants; keep the five-line limit.

## A. Outside reader (README and process map)

```
Role: a senior engineer and hiring interviewer opening the applicant's portfolio repository for the first time.
Read: <README.md>, <maps/process.md>. Read nothing else.
Constraint: the source may not be published and the author may have deliberately withheld content. Withholding is not a penalty. Check whether the withheld fact is disclosed to the reader, and whether what is written contradicts itself or overclaims.
Do:
1. 30-second read: from the title and first paragraph, what do you know and not know?
2. 2-minute read: the first screen. What impression remains? Does a limit follow an optimistic sentence on the same screen?
3. 5-minute read: the whole text. Is the hardest work visible? What does the reader learn about how this person thinks?
4. Numbers: does every number carry unit, denominator, and method? Does any sum not match its denominator? Does the same value differ across documents?
5. Evidence: is the primary evidence circular (true by construction)? Are independent verification and self-report separated?
6. Title vs body: does the body support what the title makes its subject?
7. Machine style and banned wording: bold-label bullets, three-item lists, negation pairs, repeated endings, repeated disclaimers, closing formulas, empty headings, public-text bans. Count them with quotes.
8. Maps: from the first screen (two levels) alone, what is clear? Category-only nodes, missing important branches, duplication between maps.
9. Structure counts: report (a) nodes with exactly one child and three examples, and (b) leaves with fewer than three detail items and internal nodes with fewer than two, with three examples. Also count nodes without detail, leaves without a reference phrase, one-child chains inside details, `Below:` child listings, location-only references, leaves without a concrete value, and disguised child listings. For each section, count follow-up questions (what, why, how much, how you would know) that no leaf answers. Judge by (a) and (b); do not judge by depth.
10. Filter: list nodes and sentences that satisfy neither "interviewer interest" nor "new teammate necessity", with quotes.
11. Ten interview questions this document still cannot answer.
12. Verdict: would you interview this person based on this repository? The four smallest changes that get a yes.
```

## B. New teammate (structure map)

```
Role: a developer who knows Python, HTTP, TCP, and Android in general but not this project or domain. You are joining the project and opening the structure map for the first time.
Read: <maps/structure.md>, <README.md>. You cannot see the source or the analysis document.
Constraint: in showcase mode, missing file and function names are not a penalty. Check whether the map discloses what it withheld.
Do:
1. Write 30 reader scenarios yourself: where to start reading, trace one request, add a feature, what a change breaks, state and crash behavior, cause of a common symptom, how to run tests and what they cover, log types, environment reproduction, what not to touch, terminology, known traps, plus a few project-specific questions.
2. Answer each from the map alone and judge YES / YES(wakened) / PARTIAL / NO. Name the nodes used and what is missing.
3. Terminology: table of first use and definition. Find undefined terms, definitions that appear after use, and one word with two meanings.
4. Internal contradictions (numbers, direction, scope). Pay special attention to words pointing in opposite directions (for example "server call").
5. "Symptom to cause" section: for each symptom, (a) which log shows what, (b) whether the healthy shape is described, (c) whether a distinguishing clue exists. Count usable / half / unusable.
6. Does the map follow the reading rules it introduces?
7. With only two levels expanded, does the order help the reader?
8. Restatement nodes, machine style, public-text bans.
9. Structure counts: report (a) nodes with exactly one child and three examples, and (b) leaves with fewer than three detail items and internal nodes with fewer than two, with three examples. Also count nodes without detail, leaves without a reference phrase, one-child chains inside details, `Below:` child listings, location-only references, leaves without a concrete value, and disguised child listings. For each section, count follow-up questions that no leaf answers. Judge by (a) and (b); do not judge by depth.
10. Filter: list nodes and sentences that satisfy neither condition, with quotes.
11. Verdict and the five highest-impact fixes.
```

## C. Fact check

```
Role: fact checker. Check every factual claim in the documents against its source.
Read: <README.md>, <maps/process.md>, <maps/structure.md>, the analysis document <analysis/>, and the commit facts <facts ledger>. Read the source repository at <path> read-only (git log, git show, grep, wc). Do not create or modify files. Do not run tests or the app (re-run results are in <work folder>/analysis/test-rerun.txt).
Do:
1. Extract every number, date, index, name, and causal claim and number it.
2. Classify each as CONFIRMED, CONTRADICTED, or UNSUPPORTED with evidence (file:line, commit, command output). Open the cited line; a partial match is CONTRADICTED, and separate the correct part from the wrong part. Re-count indices and totals with commands. A claim whose source you could not open is UNSUPPORTED; check whether it is marked Unverified.
3. Find mixed units (static counts vs run results, modules vs bundles, per-set vs total).
4. Find sentences that do not come from the analysis document, especially invented composition, configuration timing, and term definitions.
5. Table of the same fact across the three documents: do the values agree?
6. Find counterexamples to sweeping assertions ("I built it", "I did not touch it", "only with").
7. Judge the correctness of suspected contradictions (the author did not tell you; find them yourself).
```

## D. Disclosure and style

```
Role: pre-publication auditor. Check whether excluded content appears, whether the public bar is met, and whether the style is machine-like.
Read: <README.md>, <maps/*.md>, <docs/markmap/*.html>, the excluded-topic list <forbidden list> and its source notes <pending list>, and the disclosure rules <disclosure-rules.md>. The analysis document may be read.
Do:
1. For each excluded topic: find direct mentions, indirect exposure, the same story with only the month removed, and softened wording that hides reality. Quote each. Verdict: pass / no direct mention but indirect exposure / fail.
2. Public bar: identifiers (package names, app versions, addresses, internal names), file and function names, secrets, tokens, local paths, configuration keys, error identifiers, history numbers.
3. Method detail: ordered descriptions that could read as a bypass, tool-name clusters. Do not make a legal judgment; say only "too detailed" or "acceptable".
4. Operational vocabulary that reveals how the work was done (requests, acknowledgements, parallel work, time limits, rule promotion). A story from a specific period with only the month removed also counts.
5. Authorship claims ("I built it", "on my own") and contradictions across documents.
6. Unverified: numbers with no source, and assertions with no source that are not marked Unverified.
7. Style counts: bold-label bullets, negation pairs, three-item lists, repeated endings, repeated disclaimers, closing formulas, empty headings, emoji, dashes. Compare with <previous counts> when available.
```

## E. Regression check (after fixes)

```
Role: regression reviewer. Read-only.
Target: the final public text only. Do not read earlier drafts, HTML copies, or deployed pages.
Read: final <README.md>, <maps/*.md>, previous reports <review/A...D>, and the excluded-topic list <forbidden list>.
Do:
1. Judge every previous blocker and major in a closure table (FIXED / PARTIAL / OPEN / REMOVED). Quote the new text.
2. Fact-check claims introduced by the fixes: new assertions, new numbers, new term definitions.
3. Find violations introduced by the fixes: new one-child nodes (including a section with one top-level bullet), new nodes without detail, new details below the item minimum, new leaves without a reference phrase, new one-child chains, new prose details, new `Below:` lines, new location-only references, new leaves without a concrete value, new disguised child listings, new public-text violations, new unsourced numbers, missing Unverified. Report only violations that the fix introduced.
4. Re-audit excluded topics from scratch.
5. Compare structure counts and style counts with the previous round.
6. Write new defects with severity.
7. Verdict and the five highest-impact fixes.
```
