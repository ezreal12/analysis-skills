# Verification

The author cannot see their own mistakes. This procedure makes **independent reviewers attack the final text**, then tracks every finding in a closure table.

## Order

Run the gates in this order, by step slug:

`[[step:fragment-checks]]` → `[[step:assemble]]` → `[[step:review]]` → `[[step:revise]]` → `[[step:html]]` → `[[step:copy-html]]` → `[[step:leak]]` → `[[step:repo]]` → `[[step:push]]` → `[[step:pages]]`

The default is one review → fix → re-verify round. If a blocker remains after re-verification, re-run only the reviewer responsible. Run the whole set twice only when the blocker is structural (title, first screen, map shape).

Tell the user before `[[step:review]]`: four reviewer agents take 8 to 15 minutes per round and consume many tokens. Start the four in parallel.

## Structure and counts

```
python <skill folder>/scripts/run_gates.py maps/process.md maps/structure.md \
  --ledger <work folder>/facts-ledger.md \
  --forbidden <work folder>/forbidden.txt \
  --mode public|showcase
```

`run_gates.py` runs the style gate, then the ledger and forbidden gates in a fixed order and stops at the first failure. The pass criteria are zero `ERROR` lines and `RESULT: PASS`.

`check_style.py` guarantees only the following. Do not read "zero errors" as "publication ready".

- **Map files (ERROR):** one-child node, a node with no `>` detail (leaf or internal), leaf detail under three items, internal detail under two items, leaf detail under 40 letters or digits, leaf with no reference phrase, `Below:` child listing, location-only reference, leaf with no concrete value and no `Unverified`, disguised child listing in `Groups:`/`Key:`, one-child chain inside a detail, missing front matter. Inside a `generated-start`/`generated-end` region, node-shape rules are skipped; public-text rules still apply.
- **README and maps (ERROR):** emoji and symbols (including arrows), banned headings (What I did, Overview, Key features, Expected impact, Conclusion, Summary, Wrap-up), unfinished wording (`{{ }}`, "[needs verification]", "to be written", "TODO: interview"), a reader role in a heading, title, or link text, leftover authoring notes.
- **README and maps, whole file including comments (ERROR):** public-text patterns. Internal citations, file names and extensions, tool versions, commands, AI-related wording, operational vocabulary, bypass wording, history numbers, error identifiers, configuration keys, addresses, local paths.
- **README only (ERROR):** a colon subtitle in a heading, more than five bold-label bullets.
- **Warnings (judge each; record counts before and after):** labels over 60 characters, authorship claims, closing formulas, promotional adjectives, negation pairs, repeated sentence endings, repeated connectives, two or more em dashes in a paragraph, repeated disclaimers, repeated parenthetical tags.

What the tools **do not** check:

- Public-standards items not in the pattern list, such as a missing `Unverified` or a number with no source.
- A section with only one top-level bullet. That is the same defect as a one-child node, but `check_style.py` does not catch it; count it by hand.
- Meaning-level leaks. String matching cannot see a paragraph that describes the source structure.
- Whether the facts are true. Only reviewers and source checks can establish that.

## Detail counts

- `check_style.py` prints the count keys defined in `references/map-rules.md`. Confirm the structural keys are zero: `one_child_nodes`, `nodes_without_detail`, `leaf_detail_under_3`, `internal_detail_under_2`, `thin_leaf_detail`, `leaves_without_reference`, `leaves_without_concrete_value`, `detail_one_child_links`, `child_list_lines`, `navigation_only_refs`, `disguised_child_listing`. `unverified_leaves` need not be zero; record the value.
- `markmap_tree.py stats` must show `one_child_nodes`, `nodes_detail_under_2_items`, `detail_one_child_links`, `nodes_without_detail` at zero.
- Count top-level bullets per `##` section by hand; every section needs two or more.
- Depth (`max_depth`) is a reported result, not a gate.
- Record the **local node count** for the browser check: `stats.nodes` plus heading lines (`#`, `##`). Detail lines and table rows are not nodes.

## Adversarial reviewers (final text)

- The target is the **final text**: README and map sources with template comments removed. HTML copies and deployed pages are not review targets; changes after the copy are checked separately.
- Start four reviewers in parallel with the prompts in `references/review-prompts.md`. Never tell them the author's conclusions or what was already fixed.
- Each finding states a quote, the problem, and one replacement sentence.

| Reviewer | Looks at | May read | Output |
|---|---|---|---|
| A. Outside reader | README and process map: what survives a 1-minute and a 5-minute read | Only those two documents | `review/A-outside-reader.md` |
| B. New teammate | Structure map: run 30 reader scenarios | Structure map and README only | `review/B-newcomer.md` |
| C. Fact check | Every factual claim in all three documents | Analysis document, source repository (read-only), facts ledger | `review/C-facts.md` |
| D. Disclosure and style | Forbidden topics, public bar, authorship claims, style counts | Three documents, forbidden list, disclosure rules | `review/D-disclosure.md` |

**Severity**

| Severity | Definition |
|---|---|
| blocker | A reader gets the wrong model; a false or unsupported assertion; content the user excluded; a leak; the first screen hides a limit |
| major | The reader is blocked or can misread; circular evidence; an undefined key term; mixed units; a one-child node |
| minor | Style, duplication, wording |

## Reader scenarios (reviewer B)

The structure map's bar is reader scenarios, not node count. The reviewer writes 30 questions a new teammate would ask (where to start, tracing one request, adding a feature, what a change breaks, state and crash behavior, causes of common symptoms, how to run tests and what they cover, log types, environment reproduction, what not to touch, terminology, known traps) and judges whether the map alone answers them.

- YES: the map answers, or a clear direction is given. "Weak" means the core exists with a caveat.
- PARTIAL: the core answer exists but one missing piece blocks the reader.
- NO: no answer.

Pass: 15 or more YES (weak counted) and at most 3 NO. In showcase mode, missing file names or commands are not penalized; a missing statement that something was withheld is penalized.

## Fixes

- Fix blockers and majors. If a major is not fixed, say why in the report. Judge minors individually.
- When fixing facts, re-count the value, update the ledger first, then the documents.
- Items that need a user decision move to the decision list.

## Re-verification

If anything changed, **re-verify the revised text**.

1. Re-run structure and count checks on the revised text.
2. Run reviewer E (regression): judge every previous blocker and major in the closure table, and search for violations introduced by the fixes.
3. If you did not re-verify, write "revised text not re-verified" and the reason in the report.

**Gate before `[[step:html]]`:**

- Structure and count checks pass.
- Zero blockers. Items that need a user decision are not blockers; they go on the decision list.
- Majors are fixed, or the reason is in the report.
- Zero forbidden-topic hits.
- Zero content-filter violations (reviewers A and B).
- Reader scenarios: 15 or more YES and at most 3 NO.

Show the decision list and remaining weaknesses when asking for confirmation. The decision list includes: interview questions created by excluded content, missing evidence (video, screenshots), and descriptions shortened for legal risk.

## Markmap quality

- Convert each map with the MCP and confirm the quality check passes. Never use `skipQualityCheck`.
- If the MCP rejects a prose detail, rewrite it as a list or table. Shorten labels over 60 characters.
- If you change anything, go back to `[[step:fragment-checks]]`.

## HTML copy

- Copy the MCP HTML to the two files under `docs/markmap/`. The names must match what `check_portfolio_repo.py` expects.
- Do not compare bytes after copying; line-ending conversion changes them. Compare structure in `[[step:pages]]`.

## Leak check

```
python <skill folder>/scripts/check_forbidden.py <forbidden list> README.md maps docs/markmap
python <skill folder>/scripts/check_public_leak.py --source <source> --target <repo folder> --target <maps folder> --deny <denylist>
```

- Zero hits and zero errors.
- Judge leak warnings one by one. Add an allowance only with user agreement.
- `check_style.py` does not catch every public-text category. Search the final text again and judge the hits yourself.

## Repository check

```
python <skill folder>/scripts/check_portfolio_repo.py <repo folder> --mode public|showcase \
  --pages-url <Pages URL> --local-root <work folder> [--forbid <source URL>]
```

- Zero errors. Template placeholders (`{{ }}`) and unfinished wording fail.
- A Mermaid block or a map copy (image or Markdown) fails.

## Confirmation and push

1. Show the decision list and remaining weaknesses; get confirmation. Do not commit or push before that.
2. Confirm the active account with `gh auth status`. A different account than the repository owner causes a 403.
3. Switch to the owner, push, and switch back: `gh auth switch --user <owner>` → push → `gh auth switch --user <original>`.
4. Report the switch.

## Browser check after deployment

For each map:

1. Open the deployed URL.
2. Press expand-all.
3. Count collapsed nodes on screen; they must be 0.
4. Find the deepest label in the local source and confirm it is visible on the deployed page.
5. Count the deployed nodes (developer tools console; record the selector) and compare with the local node count from the detail-count section.
6. Do not compare bytes. Compare collapsed count, node count, and the deepest label.
7. Record date, URL, collapsed count after expanding, local and deployed node counts, and whether the deepest label was visible. State anything you could not check.

## Reporting

- Never present an unmeasured value as measured. Separate tool output, hand counts, and estimates.
- Name what you did not check: physical device, deployed browser, unjudged reader scenarios.
- Re-verification: after fixing, re-verify the revised text, or say that you did not.
- `Unverified`: a claim whose source you did not open. Remove numbers with no source.

## Establishing facts

- **Re-count numbers and indices with commands.** Do not copy them from a document. Example: `git rev-list --count <sha>`. Record the command in the ledger.
- Treat an analysis document sentence as its author's claim. Classify against source code, commits, and logs as CONFIRMED, CONTRADICTED, or UNSUPPORTED. Open the cited line; a partial match is CONTRADICTED.
- When a value appears in several documents, define it once in the ledger and reconcile with `check_ledger.py`.

## Test re-run

Never write "tests were not re-run" when they can be run.

1. The source repository is read-only. Run in a work copy (read-only worktree in showcase mode, or a temporary worktree).
2. Use a copy with line-ending conversion disabled: `git -c core.autocrlf=false worktree add --detach <temp path> <sha>`. A converted Windows checkout breaks byte-comparison tests.
3. Install dependencies only in a temporary virtual environment outside the work folder. Never install into the system Python or the source repository. Limit packages to the project's requirements and report what was installed.
4. Keep caches and bytecode out of the copy (`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider` where applicable). Set a timeout.
5. Record date, environment (OS, interpreter), pass/fail/error/skip counts, and duration. Split failures into environment and code causes, and write only what you confirmed.
6. If the environment differs from production, say so.
7. Remove temporary worktrees (`git worktree remove --force`) and tell the user where the temporary virtual environment was.
8. If tests cannot run, write the reason once in the report and do not repeat it elsewhere.

## Closure table

Keep reviewer reports in `review/` and one closure table with these columns:

| ID | Severity | Finding (quote) | Verdict | New text or reason |
|---|---|---|---|---|

Verdict is FIXED, PARTIAL, OPEN, or REMOVED (the claim no longer exists).
