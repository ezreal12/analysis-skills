# Pipeline

The detailed procedure for `portfolio-readme`. `SKILL.md` holds the rules; this file holds the order and the commands. Step identifiers are stable; refer to them as `[[step:<id>]]` and never by number.

A failing gate returns to its own step. Do not skip forward.

---

## step:mode — detect the mode

- The user asks to apply interview output or a video to a portfolio this skill already made → `references/update-mode.md`.
- The user asks to **rewrite** an existing portfolio (style, shape, or facts) → rewrite mode. Reuse the work folder and skip the new analysis in `[[step:facts]]`, but ask the new input questions from `[[step:input]]` and run `[[step:fragments]]` through `[[step:pages]]` again. Keep README section marker ids. Ask before renaming a published map file; the old link breaks.
- If `<work folder>/state.json` exists, say what is there and ask whether to continue or start over.
- Otherwise this is a fresh run: start at `[[step:input]]`.

---

## step:input — collect and confirm inputs

Ask several questions in one message, but ask sensitive items separately. Do not re-ask what the user already said. **An empty reply or a skipped choice is not an answer.** Ask again.

**Decisions about document content pass a filter.** Any item that asks the user what to put in the documents must satisfy "interviewer interest" or "new teammate necessity"; otherwise drop it instead of asking. Inputs required by the agreed rules (visibility, value sentence, excluded topics, disclosure) are never filtered out.

**Basics (one message)**

1. **Source GitHub repository:** URL or `owner/name`.
2. **Can the source be public?** Yes / No.
3. **Only when it cannot:** the new repository name (default `<source>-portfolio`), the account to create it under (from `gh auth status`), and which real names may be published (company, client, service, game, internal system); the rest go into `denylist.txt`.
4. **Optional:** an existing portfolio-interview result file or demo video.

**Content (one item at a time)**

5. **The project's value in one sentence.** "What this project tried to do, and how." It becomes the title. It must name the method and the subject, not a product or game name. If the user does not know, offer 2 or 3 candidates; never guess.
6. **What must not be published.** Topics or sentences. Examples: AI tool use, failed attempts, legally sensitive introduction sentences, methods that read as a bypass. Record "none" when there is none. Move the answer into `forbidden.txt` (`templates/forbidden.txt`).
7. **Whether to disclose AI tool use.** Confirm after showing the co-author trailer counts from `facts.md`. If not disclosed, do not claim sole authorship and do not add co-author trailers (`references/writing-guide.md` rule 27). Warn that interviewers may ask about scale and speed.
8. **Analysis scope.** Everything, or only since a certain point, or only key documents. If a tool or method is the subject of the project, ask when it was introduced.
9. **Identifying your commits.** If there are no co-authors, is it acceptable to count every commit as yours?

Then report and confirm in one message: the mode, the source repository and clone location, the target repository and branch, the `gh` account, the work folder, the analysis output path, and the cost of review (four agents, 8 to 15 minutes per round). This confirmation also satisfies `analysis-md-writer` step 1-3.

**Never guess visibility.** Without an explicit answer, do not continue. Guessing "public" can publish company code irreversibly.

---

## step:source — clone and check the account

Use the commands in `references/github-ops.md`.

- **Account:** the account that can read the source may differ from the account that writes the result. Warn before switching and switch back at the end.
- **Clone:** clone the full history into `<work folder>/source`. Never shallow-clone; commit history is evidence. Look at all remote branches.
- **Showcase mode:** immediately disable the push URL: `git -C source remote set-url --push origin no-push`. Remove the path that could push to the source repository.
- **Public mode:** confirm and record `permissions.push`, the default branch, visibility, and any existing Pages configuration. If push permission is missing, stop and ask.

---

## step:facts — collect facts

Collect what can be established without an interview. The categories are in `references/interviewer-questions.md`.

1. **Identify your commits.** Compare `gh api user` (login, name, email) with `git log` authors. If nothing matches, ask once; the user may have committed with a company address.
2. **Commit history facts:**
   `python <skill folder>/scripts/git_facts.py <work folder>/source --me "<pattern>" --out <work folder>/facts.md`
   The output covers the period, active days, commits per author, your areas, fix-type commits, hot files, TODO/FIXME, stack/test/CI clues, **branches ahead of HEAD**, and **co-author trailer counts**. It does not interpret.
3. **Choose the analysed branch.** If `facts.md` lists a branch ahead of the default, the real work may not be on the default branch. Ask which branch to use. Open it as a read-only worktree (`branch-view/`), update `state.json` (`source_branch`, `analyzed_commit`), and re-run `git_facts.py` on that branch. Report the difference and why.
4. **Show the co-author trailer counts** and confirm input item 7.
5. **Full analysis.** Run `analysis-md-writer` with the analysis branch copy as the target and `<work folder>/analysis/<repo>-analysis.md` as the output. **Always pass the output path**; the default would create the analysis inside the repository and it could be committed. For large repositories, build the inventory first and split by area across at most four parallel workers, each with its own `analysis/parts/<two-digit>-<area>-analysis.md`. Concatenate in order and compare with the inventory. The analysis feeds the structure map and the README structure section.
6. Read the original README, docs, configuration, tests, and CI files to fill the eight categories. Read work logs or learning notes if present, but treat their sentences as their author's claim until checked against code and commits.
7. **Create the facts ledger.** Copy `templates/facts-ledger.md` to `<work folder>/facts-ledger.md` and record every number, index, and claim with the command that produced it. Different units get different rows. **This ledger is the only source for numbers.** Take final values from final artifacts or logs, never from intermediate output.
8. **Re-run tests.** If tests exist, follow `references/verification.md`, then write the result to `analysis/test-rerun.txt` and the ledger.

---

## step:fragments — write map fragments

The two maps answer different questions. Do not write the same content twice.

| | Process map | Structure map |
|---|---|---|
| Question | What did you try to find out, how, and how far did you verify it? | How do I work in this project? |
| Unit | Claims with evidence, plus limits | Components (files in public mode) |
| Node count | Unlimited; the filter and the evidence decide | Unlimited; two levels expanded on first view |
| Done when | The first screen shows the result and the limits | 15 or more of 30 reader scenarios answer YES, and at most 3 answer NO |

**Divide into fragments (lesson 27).** Write each map as H2 fragments: `maps/fragments/<map>-<two-digit>-<name>.md`, each starting with `## `. Fragment order is final order. Write `review/fragment-plan.md` first (fragment, owner, status). One worker per fragment. With two or more fragments, run up to four workers in parallel; each writes only its own file and reads the guide branch, ledger, and `pending.md` read-only. Check that each fragment starts with `## ` before combining.

**Process map:** fill `templates/process-map.md`, then split into fragments. Delete authoring notes. A branch with no evidence is not written; record it in `pending.md`.

**Structure map, public mode:**

1. Fill the guide branches in `templates/structure-map.md` (keep the `public` mode block, delete the `showcase` block) and save as `maps/structure-guide.md`.
2. Build the per-file branch from the analysis document with `analysis-md-markmap`: run its converter, polish labels, and verify counts. Do not generate the HTML here.
3. Merge:
   `python <skill folder>/scripts/build_structure_map.py --guide maps/structure-guide.md --detail maps/structure-detail.md --source-root <work folder>/source --repo-url https://github.com/<owner>/<repo> --ref <analyzed_commit> --out maps/structure.md`
   The merge converts absolute paths to repository-relative links and wraps the inserted branch between `<!-- portfolio-readme:generated-start -->` and `<!-- portfolio-readme:generated-end -->`.
4. The merged map goes through the same whole-document checks as everything else. The generated branch is exempt from node-shape rules (it is a faithful copy) but not from public-text rules.

**Structure map, showcase mode:** fill `templates/structure-map.md` (keep the `showcase` mode block, delete the `public` block) at component level. No file names, function names, or code. Record the coverage of every top-level module in `coverage.md`; that table is the "everything included" bar for showcase mode.

---

## step:fragment-checks — unwrap and check each fragment

Run per fragment, up to four in parallel. Only passing fragments move on. Record error counts and pass state per fragment in `review/style-counts.md`. Fix only failing fragments.

```
python <skill folder>/scripts/markmap_tree.py unwrap maps/fragments/<fragment>.md maps/fragments/<fragment>.unwrapped.md
python <skill folder>/scripts/check_style.py maps/fragments/<fragment>.unwrapped.md
python <skill folder>/scripts/markmap_tree.py stats maps/fragments/<fragment>.unwrapped.md
```

- `unwrap` moves a single child into the parent's detail. Confirm `check_style.py` reports zero errors afterwards. If a one-child node remains, run `unwrap` again or fix it by hand.
- `check_style.py` errors must be zero. Thin leaves, chains inside details, and missing details are errors. Judge each style warning individually and record counts.
- `stats` reports node count and maximum depth. Depth is measured and reported, never a target.
- Never send a failing fragment to `[[step:assemble]]`.

---

## step:assemble — assemble and check whole documents

```
python <skill folder>/scripts/markmap_tree.py assemble <base.md> <fragment.md> [...] <out.md>
python <skill folder>/scripts/markmap_tree.py stats maps/process.md
python <skill folder>/scripts/markmap_tree.py stats maps/structure.md
python <skill folder>/scripts/check_ledger.py <work folder>/facts-ledger.md README.md maps/process.md maps/structure.md
python <skill folder>/scripts/check_forbidden.py <work folder>/forbidden.txt README.md maps   # when input item 6 is not "none"
python <skill folder>/scripts/run_gates.py maps/process.md maps/structure.md --ledger <work folder>/facts-ledger.md --forbidden <work folder>/forbidden.txt --mode <public|showcase>
```

- `assemble` combines fragments in their original H2 order. Match renamed sections by body, not title (lesson 28).
- `run_gates.py` runs the style gate and the optional ledger and forbidden gates in one order, so the order cannot be skipped. It must end with `RESULT: PASS`.
- `check_style.py` errors must be zero. Judge style counts individually and record the fixed numbers in `review/style-counts.md`. Never twist a sentence to move one metric.
- `check_ledger.py` must report zero wrong values and zero numbers that are absent from the ledger (`--numbers` turns unknown numbers into warnings you must judge).
- `check_forbidden.py` hits must be zero.

---

## step:readme — write the README

- **Public mode:** copy the existing README to `readme-original.md`; rewrite it with `templates/README-public.md`; move the existing install, run, configuration, and usage text **verbatim** into the run section, and license or contribution notes into "Other". Keep badges and screenshots under the header. Do not fix existing text that disagrees with the code; report it instead.
- **Showcase mode:** write `showcase/README.md` with `templates/README-showcase.md`.
- **Read `references/writing-guide.md` before writing.** The opening question/answer table, status table, decisions and alternatives, one failure with real values, and a limitation that starts with a concrete fact are the core.
- **Section markers:** wrap every section in `<!-- portfolio-readme:begin <id> -->` and `<!-- portfolio-readme:end <id> -->`. They are invisible on GitHub and update mode uses them. Keep a marker pair empty when there is no evidence. Ids are fixed in `templates/sections.json`; titles are written to fit the content.
- **No unfinished wording in a public artifact.** No "to be written", "[needs verification]", "TODO: interview". Blanks go to `pending.md`.
- README and process map must state the same facts with the same values, taken from the ledger.
- Refer to a map by its link text ("research process map"), never by file name (lesson 26).

---

## step:review — adversarial review

Follow `references/verification.md` and `references/review-prompts.md`.

1. Start four reviewers in parallel, each blind to the others: outside reader (A), new teammate (B), fact check (C), disclosure and style (D). Never give them your conclusions or hypotheses.
2. Reviewers read the **final version** (marked-up copy with evidence lines). A public-only copy cannot support fact checking.
3. Classify findings as blocker, major, or minor and build the closure table. Re-count numbers and indices with commands and fix the ledger first.
4. Treat a reviewer verdict as something to check. Open the cited line before deleting a "no evidence" finding, and open it for "evidence present" too. Partial matches count as mismatches (lessons 12, 13).
5. Gate: `[[step:assemble]]` passes (zero structure errors), zero blockers, zero forbidden hits, zero filter violations. Items that need a user decision go to the decision list.
6. One round by default. Re-run only the reviewer responsible when a blocker is structural.

---

## step:revise — fix findings and re-verify

- Fix the findings, then re-run `[[step:fragment-checks]]`, `[[step:assemble]]`, and `[[step:readme]]` commands before continuing.
- **Re-verify the revised text** with one regression reviewer (E): closure table, new claims introduced by fixes, a fresh forbidden-topic audit, and a style-count comparison.
- Never report completion after machine checks only. If you did not re-verify, say so in `[[step:report]]`.
- Items that need a user decision stay on the decision list.

---

## step:html — generate map HTML

1. Call `markdown_to_mindmap` once per map with `inputPath` (absolute), `filename` (`markmap-<repo>-process` / `markmap-<repo>-structure`), and `format: html`.
2. On `quality_check_failed`, read `problems` and `how_to_fix`, fix the Markdown, and call again. Never use `skipQualityCheck`. Rewrite rejected details as tables or lists by hand; do not auto-split sentences.
3. Record `htmlFilePath`. This HTML is the deployment artifact.

---

## step:copy-html — copy pages

1. Copy the results to `docs/markmap/process.html` and `docs/markmap/structure.html` (public: `source/docs/markmap/`; showcase: `showcase/docs/markmap/`).
2. When enabling Pages for the first time, create an empty `docs/.nojekyll` so Jekyll serves the HTML untouched.

---

## step:leak — leak check (showcase mode)

Apply the bar in `references/disclosure-rules.md`, then check:

```
python <skill folder>/scripts/check_public_leak.py --source <work folder>/source \
  --target <work folder>/showcase --target <work folder>/maps \
  --deny <work folder>/denylist.txt
```

- Public mode skips this: the source is already public. Run `check_forbidden.py` instead.
- Run this **after** `[[step:copy-html]]` so the copied HTML is included.
- Fix until errors are zero: copied lines, code files, secrets, internal addresses, local paths, denied terms.
- Judge warnings one by one: file names, defined identifiers, hosts from the source, email addresses. Add an allowance only with user agreement.
- Meaning-level leaks cannot be caught by string matching. Read the result before pushing.

---

## step:repo — repository check

```
python <skill folder>/scripts/check_portfolio_repo.py <work copy> --mode public|showcase \
  --pages-url <expected Pages URL> --local-root <work folder> [--forbid <source repo URL>]
```

- Zero errors. It checks section markers, required sections, leftovers (`{{ }}`), unfinished wording, attached map images or sources, Mermaid, map links, reader roles in map names, and local paths.
- In showcase mode pass the source repository URL and name to `--forbid`.
- What the script cannot see is the reviewers' job.

---

## step:push — confirm, commit, push

**Get one confirmation before pushing.** Show:

- Files that will change or be created.
- Target repository and branch.
- Account to be used.
- Leak-check result in showcase mode.
- Gate results from `[[step:review]]` and `[[step:revise]]`, plus the decision list (interview questions created by excluded content, missing evidence, reduced depth).
- Whether the revised text was re-verified.

Pushing to a public repository or creating a new one is hard to undo, so this confirmation is never skipped. Do not create the new repository before approval. Never push beyond the approved scope.

- **Commit:** add changed files **by path**; never `git add -A` and never add a folder. The commit author is the account confirmed in `[[step:input]]`. Co-author trailers follow input item 7. If an already-pushed commit has a trailer and the user chose not to disclose, do not rewrite history; report it.
- **Account:** a 403 means the active `gh` account is not the repository owner (lesson 34). Switch to the owner, push, switch back, and report the switch.
- **Public mode:** commit and push the default branch from `source/`. No pull request.
- **Showcase mode:** confirm the name is free, `git init -b main` in `showcase/`, commit, then `gh repo create <account>/<name> --public --source <work folder>/showcase --push`. Never clone or fork the source to create it; deleted files remain in history.

---

## step:pages — enable Pages and check in a browser

**Pages:** follow `references/github-ops.md`.

- If Pages is already configured differently, do not change it; ask.
- If Pages cannot be enabled (for example a private repository on a free plan), do not change visibility; explain the options.
- If the actual URL differs from the README (custom domain), fix the links and push again.
- Confirm both map URLs return HTTP 200 after the build.

**Browser check with `bsk`:** confirm commands with `bsk --help`.

1. `bsk status`; start the daemon if needed.
2. `bsk session start` and keep the session id.
3. `bsk navigate <Pages URL> --session <id> --wait-until load` for each map.
4. `bsk snapshot --session <id>` to find the expand-all control.
5. `bsk click <ref> --session <id>`.
6. `bsk evaluate "<JS>" --session <id>` to count nodes, collapsed items (must be 0), and confirm the deepest label is visible.
7. Record URL, collapsed count, deepest label, node count and depth compared with the local map in `review/browser-check.md` (lesson 31). Never compare bytes (lesson 32).
8. `bsk session stop`.

Anything you could not check goes into `[[step:report]]` with the reason. Never claim a check you did not run.

---

## step:report — report

- Repository URL, both Pages URLs, mode, account (and whether it was switched back), analysed branch and commit.
- Gate results: final line of each script, reviewer verdicts, kinds of blockers fixed.
- **Re-verification:** whether the revised text was re-verified; if not, say so.
- **Not checked:** final re-verification, browser check, production run. Never present an unmeasured value as measured (lesson 37).
- Measured depth and node count; when over 1,000 nodes, say so and what you asked the user.
- Test re-run result and the location and cleanup state of temporary virtual environments and worktrees.
- Decision list: what the user decided or still must decide.
- `pending.md` summary: how many blanks need an interview, and the video slot.
- Existing README text that disagreed with the code (public mode).
- Work folder location; ask the user not to delete it because update mode re-reads it.
- A reminder to `git pull` when the user keeps a local copy (public mode).
