<!--
AUTHORING NOTE — delete this comment block before saving.

Rules: references/writing-guide.md. Node rules do not apply to the README.
Every example and placeholder here is fake. Replace it all.
-->
<!-- portfolio-readme:begin header -->
# {{Project name — keep the existing title; if the title is only a name, add the value in the next sentence}}

{{Opening paragraph, 3 to 5 sentences: whose problem, solved how, and what made it hard, with constraint values}}

| Question | Answer |
|---|---|
| What was done | {{one sentence}} |
| Why it was hard | {{the constraint as a value}} |
| Scope | {{solo or team. If team, your components and contribution, stated once}} |
| How it was verified | {{tests, real use, comparison target. Do not use agreement that is true by construction}} |

{{Existing badges and screenshots go here. Delete this line when there are none.}}
<!-- portfolio-readme:end header -->

<!-- portfolio-readme:begin video -->
<!-- portfolio-readme:end video -->

<!-- portfolio-readme:begin maps -->
## Go deeper

The detail that does not fit here is expanded into two interactive maps. Click a node to fold or unfold it, and press `/` to search. Every node has an evidence link.

- [Research process map]({{Pages URL}}markmap/process.html)
  {{One line: the question it answers and what a reader gets from it}}
- [System structure map]({{Pages URL}}markmap/structure.html)
  {{One line: the question it answers and what a reader gets from it}}
<!-- portfolio-readme:end maps -->

<!-- portfolio-readme:begin overview -->
## {{A title that states the problem}}

{{2 to 3 paragraphs: the problem, the constraint, and the approach}}

### How far it works today

| Range | Verified | Environment | Not observed |
|---|---|---|---|
| {{range}} | {{yes/no, with the method}} | {{environment}} | {{what was not observed}} |
<!-- portfolio-readme:end overview -->

<!-- portfolio-readme:begin role -->
## What I built and what I reused

| Item | Kind | Role in this project |
|---|---|---|
| {{component}} | built | {{responsibility}} |
| {{library}} | reused | {{what it does here}} |

{{One paragraph: the components and decisions you owned. No commit counts or ratios.}}
<!-- portfolio-readme:end role -->

<!-- portfolio-readme:begin architecture -->
## {{A title that states the structure}}

{{One component table and 1 to 3 flows. Each flow is a numbered list in real call order.}}

### {{Tracing one core flow}}

1. {{step, with the evidence}}
2. {{step, with the evidence}}
3. {{step, with the evidence}}
<!-- portfolio-readme:end architecture -->

<!-- portfolio-readme:begin tech -->
## Decisions and alternatives

{{3 to 5 decisions, one paragraph each: chosen option, alternative, why rejected, accepted downside. Do not repeat the same frame for every decision.}}
<!-- portfolio-readme:end tech -->

<!-- portfolio-readme:begin troubleshooting -->
## Blockers

{{1 to 4 cases with real values: symptom, hypothesis, observed value, cause, fix, re-check. At least three values per case.}}
<!-- portfolio-readme:end troubleshooting -->

<!-- portfolio-readme:begin impact -->
{{Leave empty unless the repository contains a measurement artifact. Do not invent numbers.}}
<!-- portfolio-readme:end impact -->

<!-- portfolio-readme:begin quality -->
## Tests and operations

{{Test kinds, count and location; what CI does; deployment; logging and error handling. State what the tests guarantee and what they do not.}}
<!-- portfolio-readme:end quality -->

<!-- portfolio-readme:begin retrospective -->
## What does not work yet

{{Limits that start with a concrete fact. Then what you would do differently, or that it is interview material.}}
<!-- portfolio-readme:end retrospective -->

<!-- portfolio-readme:begin background -->
## Terms

{{Terms defined at first use in the body; this section is the reference list, not the first definition.}}
<!-- portfolio-readme:end background -->

<!-- portfolio-readme:begin run -->
## How to run

{{Existing install, run, configuration, and usage text moved verbatim. Keep the original language.}}
<!-- portfolio-readme:end run -->

<!-- portfolio-readme:begin extra -->
{{License, contribution notes, and anything else moved verbatim from the old README.}}
<!-- portfolio-readme:end extra -->
