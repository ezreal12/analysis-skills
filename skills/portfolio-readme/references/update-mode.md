# Update mode: add interview output and a demo video

Use this when applying portfolio-interview output or a demo video to a portfolio this skill already made. Use the same procedure when the user provides them at the first run; apply them at the end.

## 1. Inputs

| Input | Usual location | Used for |
|---|---|---|
| `interview.md` | `./portfolio-interview/<project>/` | Polished answers per question with an evidence table |
| `portfolio-summary.md` | Same folder | Narrative summary |
| Demo video | A file path or URL from the user | README `video` section |

- If the user gives no path, look in `./portfolio-interview/<repo>/` first, then report the path you found and confirm it.
- Never move the **"Interview risk list (for the candidate, delete before submitting)"** section of `portfolio-summary.md`. It is private preparation.

## 2. Prepare

1. Read `<work folder>/state.json` for the mode, target repository, branch, account, and Pages URL.
2. Bring the target repository up to date.
   - Public mode: `git pull` in `source/`.
   - Showcase mode: `git pull` in `showcase/`.
3. Check whether the user edited the README since the last update (`git log -- README.md`).
   - Changes outside the markers stay.
   - If the user edited inside a section marker, show the difference and ask before overwriting.
4. **When the work folder is missing:**
   - `state.json` can be rebuilt from the repository (README markers, `docs/markmap/`) and `gh` queries.
   - Map source Markdown (`maps/`) cannot be recovered from HTML. Say that the process map must be rewritten and return to `[[step:facts]]` through `[[step:fragments]]`.

## 3. Move interview output

### Category to section mapping

| interview.md category | portfolio-summary.md section | README section id | Process map branch |
|---|---|---|---|
| Overview and motivation | Problem and value | `overview` | Result and limits at a glance |
| Role and contribution | Work you owned | `role` | Scope (made vs reused) |
| Technology choice | Key technical decisions | `tech` | Decisions and alternatives |
| Structure and understanding | — | `architecture` | Decisions and alternatives |
| Troubleshooting | Key experience | `troubleshooting` | Blockers |
| Outcome and value | Problem and value (value part), result of key experience | `impact` | Verification and its limits |
| Quality and operations | — | `quality` | Verification and its limits |
| Retrospective and improvement | Retrospective | `retrospective` | Limits and still unknown |

### What to move

Decide from the evidence-table verdict in `interview.md`.

| Verdict | Handling |
|---|---|
| `Confirmed` | Move it. Add an evidence link in public mode |
| `User statement` | Move it. Mark the detail's verification level as "the user's statement"; for your own portfolio that is legitimate evidence |
| `Differs from code → user confirmed: ...` | Move the confirmed version |
| `[needs verification: ...]` | Do not move. Keep it in `pending.md` |
| `[inference]` draft | Do not move |
| `unanswered` or `superseded` | Do not move |

### How to move

- **Convert to README prose.** A polished answer is spoken language: "so, what I did was..." and a question-answer flow. Rewrite it as written explanation in the user's language and style. Do not change facts or numbers.
- Merge with an existing sentence when they overlap. Never state the same fact twice.
- **Also add the fact as a node in the process map.** For example, a technology reason becomes `Reason chosen`, `Alternatives considered`, and `Accepted downside` lines in that technology's node detail. Follow `references/map-rules.md`.
- Filling an empty section means adding a heading (`## ...`) and body between its markers.
- **Showcase mode:** apply `references/disclosure-rules.md` to interview answers too. They often contain internal system names and numbers. Re-run `check_public_leak.py` after moving them.

## 4. Add the video

How to add it is the agent's judgment, based on the user's decision. See `github-ops.md` section 6 for constraints.

- Put it between the `video` section markers. The heading is `## Demo`.
- When a step requires the user to act in a web UI (for example drag and drop), describe exactly what to do where.
- In showcase mode, confirm with the user that nothing from `disclosure-rules.md` section 5 is visible on screen.
- If the video is committed, put it under `docs/media/`, never under `docs/markmap/`.

## 5. Finish

1. If the process map changed, rebuild its HTML in `[[step:html]]` and overwrite `docs/markmap/process.html` (or `interviewer.html` for an older repository). Leave the structure map unless the code changed.
2. Re-run the `[[step:review]]` gates and `[[step:revise]]` (including `[[step:leak]]` in showcase mode). When the changed sections are small, reduce `[[step:revise]]` to one regression reviewer (E).
3. Show the list of changed sections and get confirmation before pushing.
4. Update:
   - `pending.md`: remove filled blanks, keep the rest.
   - `state.json`: `applied.interview` / `applied.video` with date and input path, and `updated`.
5. Report:
   - Sections filled.
   - Items not moved and the reason (`[needs verification]`, unanswered, and so on).
   - Remaining `pending.md` blanks.
