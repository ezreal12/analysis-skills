# What interviewers want to know

Read this before writing the README and the process map. Sentence-level rules are in `writing-guide.md`. This file defines what an interviewer wants in eight categories plus background, and how far each can be written without an interview.

## Contents

1. Readers
2. Eight categories
3. Background knowledge
4. Evidence and verification levels
5. Writing notes per category
6. Sentences not to write

---

## 1. Readers

| Reader | Situation | Needs |
|---|---|---|
| **First technical interviewer** (senior engineer, team lead). Primary reader | Reads the README for 5 to 10 minutes before the interview and prepares follow-up questions | Claims and evidence, design judgment, the scope you owned |
| Resume screener | Skims for 30 seconds | A summary at the top: what, with which technology, in which role |

Emphasis for a specific role or company is `portfolio-interview` work. This skill uses role-independent criteria.

## 2. Eight categories

Category names match portfolio-interview question categories, so update mode can move answers into the same-named section.

| README section (id) | Category | What the interviewer checks | Writable without an interview | Needs an interview (`pending.md`) |
|---|---|---|---|---|
| Problem and status table (`overview`) | Overview and motivation | Can you explain the project in one or two sentences? Is the problem clear? | Features, target users, the problem solved (from README, docs, screens or API shape) | Why you built it, what was inconvenient in existing methods |
| Made vs reused (`role`) | Role and contribution | Do you separate the team's work from yours? | **Which components and decisions you owned**; areas you changed; the period (from `facts.md` areas, not counts) | Job title or role name, how far you took decisions, how you collaborated |
| Structure and key cases (`architecture`) | Structure and understanding | Can you explain a request from entry to result? | Components, core flow, data storage, external integrations (all visible in code) | None |
| Decisions and alternatives (`tech`) | Technology choice | Did requirements drive the choice? Do you know alternatives and trade-offs? | Technologies used, their role in this project, where they appear | Why chosen, alternatives considered, accepted downsides (a reason in a commit or doc counts as evidence) |
| Blockers (`troubleshooting`) | Troubleshooting | How did you find the problem, narrow the cause, and prevent recurrence? | Symptoms from fix-type commits and issues, the change (diff), tests added with it | How it was found, how the cause was narrowed, why other fixes were rejected |
| How far to trust it (`impact`) | Outcome and value | Did you measure? For whom, what value? | Release records, measurement artifacts in the repository (benchmarks, reports) | Outcome numbers, user response, time saved |
| Tests and evidence rules (`quality`) | Quality and operations | Did you consider tests, deployment, monitoring, and error handling? | Test kinds and location, CI configuration, deployment setup, logging and error handling | Real incident experience, production metrics |
| Still unknown (`retrospective`) | Retrospective and improvement | Do you know your own limits? | TODO/FIXME related to features or structure, open issues, documented constraints | "What would you change now" |

**Leave a section empty when nothing in it can be written without an interview.** Keep only the marker pair; it is invisible. Record the section and the reason in `pending.md`.

## 3. Background knowledge (`background`)

What an interviewer must know before understanding the project. Visible in code, so no interview is needed.

- **Domain terms:** recurring business vocabulary. For example "settlement", "SKU", "session replay".
- **Prerequisite technical concepts:** only what this project needs. For example "event sourcing", "RAG", "CRDT". Write 2 to 3 sentences about how this project uses it, not a textbook definition.
- **System boundary:** what is inside and outside. External APIs, other teams' systems, human steps.

## 4. Evidence and verification levels

Attach the verification level to a detail as an evidence link. Do not scatter labels such as "confidence: high" through the text. When the basis is the same document-wide, declare it once at the top (for example "numbers are measured from the commit history").

| Level | Meaning | Public mode notation | Showcase mode notation |
|---|---|---|---|
| Code-verified | Checked directly in code or configuration | file line link `blob/<sha>/<path>#L10-L20` | "Source verified (private)" |
| Commit-based | Aggregated or confirmed from commit history | commit link `commit/<sha>` or the `facts.md` aggregate | Only dates and areas, no counts |
| Document-based | Stated in the original README or docs | document line link | "According to the original document" |

In update mode, "the user's statement" (portfolio-interview `user statement`) is added (`update-mode.md`).

## 5. Writing notes per category

### Project introduction

- The first sentence covers what, for whom, and how.
- 3 to 6 main features. Each feature gets an entry point (screen, API, command) as evidence.

### Made vs reused

- For a solo project, write "solo project" and list artifacts by name. Do not write authorship claims such as "I wrote it myself" (`writing-guide.md` rule 27).
- For a team project, use the `facts.md` "your areas" table: which components and decisions you owned, and which areas you changed. **Do not use commit counts or percentages**; history numbers are banned in public text (lesson 22).
- If you cannot identify which areas are yours, leave the section empty and record it in `pending.md`.

### How it works

- One component table (component / role / location) and 1 to 3 core flows (numbered).
- Flows follow the real call order. Each step gets a file line link in public mode.
- No diagram tools. Readers who want a picture use the maps.

### Technology stack

- A table (technology / role in this project / evidence). Do not write only a category such as "React — frontend"; say what it does in this code.
- State why only with evidence: a commit message, an ADR, a document, a code comment. Otherwise send it to `pending.md`.

### Troubleshooting

- Choose candidates from `facts.md` fix-type commits and hot files. Read the diff and keep only what you can state as fact. Usually 1 to 3.
- Shape: symptom (from the commit or issue), change (what changed, from the diff), prevention (tests added with it), evidence (commit link), in one flowing paragraph. The hypothesis, observed value, cause, fix, and re-check must be readable. Do not use four bold-label bullets.
- Leave the background and reason empty and record the commit hash as a hint in `pending.md`.

### Outcomes

- Without measurement artifacts in the repository, leave it empty almost always. Never invent numbers.

### Quality and operations

- Test kinds (unit, integration, E2E), count and location, what CI does (build, test, lint, deploy), deployment method, logging and error handling.

### Limits and improvements

- Choose TODO/FIXME related to features or structure. Skip typos. Include open issues and documented constraints.
- Do not rewrite this as "the limits I know". Your awareness is interview material.

## 6. Sentences not to write

| Do not write | Why | Instead |
|---|---|---|
| "Improved performance significantly" | No measurement | Leave empty and put it in `pending.md` |
| "Designed microservices for scalability" | The reason is interview material | "Three services (`api`, `worker`, `notifier`) communicate through a message queue" |
| "Led the team and built the core features" | Leadership cannot be derived from commits | Components and decisions you owned |
| "Used various technologies" | No content | What each technology does |
| "(to be written after the interview)" | Reads as unfinished | Empty section plus `pending.md` |
| "158 of 412 commits (38%)" | History numbers are banned in public text (lesson 22) | The components and decisions you owned |
