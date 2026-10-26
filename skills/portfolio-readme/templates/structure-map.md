<!--
AUTHORING NOTE — delete this comment block before saving.

One template for both modes. Keep the block that matches the mode and delete the other one.
A leftover `<!-- mode:` marker is an error.

Node rules: references/map-rules.md (R1 to R5). This note does not repeat them.
Write details as tables, lists, or steps. Never write prose details.
Example values in this file are fake. Replace them all.
-->
---
title: {{Map name — a question. Example: what did "material A" establish?}}
description: {{What was given, how, on what evidence, and how far it was verified. Include blockers and unknowns.}}
markmap:
  initialExpandLevel: 2
---

# {{Project value as a short noun phrase}}

## How to read this map
- Purpose and source-disclosure scope
  <!-- mode:public -->
  > - Groups: what this map explains and how far the source is public.
  > - Key: source is public; file links point at the analysed commit.
  <!-- /mode:public -->
  <!-- mode:showcase -->
  > - Groups: what this map explains and what it deliberately leaves out.
  > - Key: source is not published; this map uses concepts, not file names.
  <!-- /mode:showcase -->
  - What is inside
    > - Meaning: the questions this map answers.
    > - Value: {{three or more concrete questions}}
    > - Evidence: "Result and limits at a glance" section
  - What is outside
    > - Meaning: what this map does not cover.
    > - Value: {{at least two exclusions, with a number or a link}}
    > - Evidence: "Limits and still unknown" section

## What this system is
- One-sentence definition
  > - Groups: the system in one sentence and its main boundary.
  > - Key: {{one sentence with a concrete scope value}}
  - Input and output
    > - Meaning: what enters and what leaves.
    > - Value: {{two or more concrete values}}
    > - Evidence: "Flows" section
  - Boundary
    > - Meaning: what is outside the system.
    > - Value: {{external systems, counted}}
    > - Evidence: "Component map" section

## Terms
- {{Term}}
  > - Groups: the term and the one meaning used here.
  > - Key: {{the distinction from the other meaning}}
  - Definition
    > - Meaning: what the term means in this project.
    > - Value: {{a concrete example value}}
    > - Evidence: "What this system is" section
  - Where it appears
    > - Meaning: where the term is used.
    > - Value: {{two or more locations}}
    > - Evidence: "Flows" section

## What to know first
- {{Prerequisite 1}}
  > - Groups: the first thing a new teammate must understand.
  > - Key: {{one fact with a value}}
  - Why it matters
    > - Meaning: what breaks without it.
    > - Value: {{a concrete failure or limit}}
    > - Evidence: "Known traps and limits" section
  - How it is enforced
    > - Meaning: where the rule is applied.
    > - Value: {{two or more enforcement points}}
    > - Evidence: "Promises to keep" section

## Component map
- {{Component A}}
  > - Groups: what this component receives and returns.
  > - Key: {{the most important contract}}
  - Responsibility
    > - Meaning: what this component owns.
    > - Value: {{two or more owned items}}
    > - Evidence: "Flows" section
  - Boundary
    > - Meaning: what it does not own.
    > - Value: {{two or more exclusions}}
    > - Evidence: "Component map" section
- {{Component B}}
  > - Groups: what this component receives and returns.
  > - Key: {{the most important contract}}
  - Responsibility
    > - Meaning: what this component owns.
    > - Value: {{two or more owned items}}
    > - Evidence: "Flows" section
  - Boundary
    > - Meaning: what it does not own.
    > - Value: {{two or more exclusions}}
    > - Evidence: "Component map" section

## Flows
- {{Flow 1}}
  > - Groups: the steps of one request or job.
  > - Key: {{the result and the first place to look when it fails}}
  - Steps
    > 1. {{entry point, with a concrete value}}
    > 2. {{middle step, with a concrete value}}
    > 3. {{exit, with a concrete value}}
    > - Evidence: "Component map" section
  - Failure shape
    > - Meaning: what a failure looks like.
    > - Value: {{a concrete symptom or value}}
    > - Evidence: "Symptom to cause" section

## Promises to keep
- {{Promise 1}}
  > - Groups: a contract that breaks when changed.
  > - Key: {{what breaks and how a test would notice}}
  - The promise
    > - Meaning: the exact invariant.
    > - Value: {{a number, code value, or link}}
    > - Evidence: "Test map" section
  - What breaks
    > - Meaning: the consequence of violating it.
    > - Value: {{two or more consequences}}
    > - Evidence: "Known traps and limits" section

## How a feature is built
- {{Feature 1}}
  > - Groups: the path from request to shipped behavior.
  > - Key: {{the first file or component to change}}
  - Steps
    > 1. {{step, with a concrete value}}
    > 2. {{step, with a concrete value}}
    > 3. {{step, with a concrete value}}
    > - Evidence: "Promises to keep" section
  - What it touches
    > - Meaning: the components a change reaches.
    > - Value: {{two or more components}}
    > - Evidence: "Component map" section

## Symptom to cause
- {{Symptom 1}}
  > - Groups: what to inspect and what a healthy shape looks like.
  > - Key: {{the log or value that separates this from a similar symptom}}
  - Where to look
    > - Meaning: the first observation point.
    > - Value: {{a log name, line, or value}}
    > - Evidence: "Flows" section
  - Healthy shape
    > - Meaning: what normal looks like.
    > - Value: {{a concrete value or range}}
    > - Evidence: "Test map" section

## Test map
- {{Test layer 1}}
  > - Groups: what this layer guarantees and what it does not.
  > - Key: {{the guarantee boundary}}
  - Coverage
    > - Meaning: what is tested.
    > - Value: {{a count or a concrete case}}
    > - Evidence: "Test map" section
  - Not covered
    > - Meaning: what is not tested.
    > - Value: {{two or more uncovered areas}}
    > - Evidence: "Limits and still unknown" section

## Environment and tools
- {{Environment 1}}
  > - Groups: how to reproduce the environment.
  > - Key: {{the value that most often differs}}
  - Setup
    > - Meaning: what must be installed or configured.
    > - Value: {{a concrete version or value}}
    > - Evidence: "Test map" section
  - Failure shape
    > - Meaning: what a wrong setup looks like.
    > - Value: {{a concrete error string or symptom}}
    > - Evidence: "Symptom to cause" section

## Working rules and documents
- {{Rule 1}}
  > - Groups: a rule that changes how work is done.
  > - Key: {{the consequence of ignoring it}}
  - The rule
    > - Meaning: the rule in one sentence.
    > - Value: {{a concrete value or link}}
    > - Evidence: "Promises to keep" section
  - Where documented
    > - Meaning: where the rule is recorded.
    > - Value: {{two or more locations}}
    > - Evidence: "Working rules and documents" section

## Known traps and limits
- {{Trap 1}}
  > - Groups: what looks safe but is not.
  > - Key: {{the safe alternative}}
  - The trap
    > - Meaning: the failure it causes.
    > - Value: {{a concrete symptom or value}}
    > - Evidence: "Symptom to cause" section
  - Safe path
    > - Meaning: what to do instead.
    > - Value: {{two or more concrete steps}}
    > - Evidence: "Promises to keep" section
- What is still unknown
  > - Groups: the limits of this map.
  > - Key: {{the most important unknown}}
  - Unknown items
    > - Meaning: what was not verified.
    > - Value: {{two or more `Unverified` items or a link}}
    > - Evidence: "Test map" section
  - Why it matters
    > - Meaning: what a reader cannot conclude.
    > - Value: {{two or more consequences}}
    > - Evidence: "How to read this map" section

<!-- mode:public -->
## Module and file detail
<!-- portfolio-readme:module-detail -->
<!-- The build step inserts the per-file branch here inside generated-start/end markers. -->
<!-- The generated branch is exempt from node-shape rules; public-text rules still apply. -->
<!-- /mode:public -->
