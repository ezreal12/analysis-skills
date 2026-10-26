# Disclosure bar for non-public projects

Read this when publishing a project whose source cannot be shared (an internal company project, or a personal project with copyright constraints) as a documentation-only repository.

**Bar:** the user's rule is "do not publish source code; publish only enough to understand how it works." This is the level at which a company describes an internal project in a showcase, a talk, or a paper. A reader must understand how the system works, but this document alone must not let them rebuild it or gain a clue for accessing internal systems.

## 1. Publish / do not publish

| Publish | Do not publish |
|---|---|
| The problem, the goal, and publishable outcomes | Source code, code excerpts, lines identical to the source |
| Component-level architecture and data flow | File paths, file names, directory structure |
| Algorithms and design principles (description, step lists) | Internal identifiers such as function, class, and variable names |
| Public technologies used (language, framework, open source, cloud service type) | Configuration values, secrets, internal URLs, IPs, host names, account names |
| Data kinds and conceptual models ("an order has several payment attempts") | Raw DB schema (DDL), table and column names, real data examples |
| Contribution ratio and period measured from commits | The source repository URL, internal issue numbers, colleague names |
| Real names the user allowed (company name, etc.) | Any real name not allowed → `denylist.txt` |

When a decision is hard, choose not to publish and report it as "a decision for the user".

## 2. Rewrite examples

| In the analysis document | In the public document |
|---|---|
| `OrderService.retryPayment()` retries three times with exponential backoff (`src/order/OrderService.java:120-160`) | When payment fails, the order service retries a fixed number of times with a doubling wait |
| `> if (attempt > MAX_RETRY) throw new PaymentFailedException(...)` | (Delete the code excerpt. The sentence above is enough.) |
| `kafka.bootstrap: 10.2.3.4:9092` in `config/prod.yml` | Services exchange messages through Kafka |
| `ACME-MES integration module` (the user excluded the real name) | The module that integrates with the internal production-management system |
| Three directories `services/`, `batch/`, `admin-web/` | Three components: API service, batch processor, admin web |
| Line link to the source | "Source verified (private)" |

**Pseudocode:** use a 3 to 8 step numbered list only when the algorithm needs it. Pseudocode that copies the source line structure, variable names, and branches is code in another language; do not write it.

## 3. Denylist (`denylist.txt`)

Build it from the real-name scope collected in `[[step:input]]`. One entry per line; `#` starts a comment.

```
# Company, client, and internal system names that must not be published
<company name>
<client name>
<internal system name>
# Source repository identity
<source repository name>
<source organization name>
```

- Include case variants and both native and English spellings.
- Always include the source repository and organization name unless the user allowed them.
- Add internal names discovered during analysis (server names, internal services) and report them.

## 4. Leak-check results (`check_public_leak.py`)

| Kind | Level | Handling |
|---|---|---|
| `copied-line` line identical to the source | error | rewrite as description |
| `copied-run` 12 or more consecutive identical words | error | rewrite. Copied document sentences also count |
| `code-file` a code or configuration file is present | error | remove the file |
| `secret` a value that looks like a key, token, or password | error | delete |
| `internal-addr` private IP or internal host | error | delete |
| `local-path` absolute local path | error | delete |
| `denied-term` a denied term | error | replace with a generic name |
| `file-name` a source file name | warning | replace with a component name |
| `identifier` an identifier defined in the source | warning | describe the role; keep only public library names |
| `source-host` a host that appears in the source | warning | keep public services; remove internal ones |
| `email` an email address | warning | delete unless the user deliberately published their contact |

- To keep a warning, add the string to `<work folder>/leak-allow.txt` and pass `--allow`; report the reason.
- The check also reads HTML. A markmap page stores text as HTML entities, so the script decodes them. It skips style blocks, library scripts, and code-looking lines with no letters (d3 and markmap boilerplate produced more than 100 false positives against an original web file). That is why the map sources in `maps/` must be checked too. English code lines inside HTML are not caught.
- Passing the check does not mean the document is safe. The script matches strings only; a paragraph that reproduces the source structure is a meaning-level leak. Read the result.

## 5. Adding a video or screenshot later

In update mode, when the user provides a demo video or screen image, confirm with the user whether any of the following is visible. If the agent cannot view the video, say so and hand the check to the user.

- Internal URLs, internal system names, customer data, colleague names, source code on screen.

## 6. Content the user excluded

1. In `[[step:input]]`, ask "which topics or sentences must not be published?" (AI tool use, failed attempts, legally sensitive introduction sentences, methods that read as a bypass). Move the answer into `forbidden.txt` (regular expressions with reasons) and check it with `scripts/check_forbidden.py` every time.
2. **Block the story, not the date.** "2026-09-22 to 09-29" is a work-date notation, not a story. Block "the change in that period caused this" style narrative. Removing only the month name and keeping the same story is a common relapse.
3. **Do not hide reality with softer wording.** Rewriting "moved and refactored the environment" when that is not what happened is a lie. Do not write it, or disclose that it is not covered.
4. **Do not stay silent; disclose.** Where the excluded content changes the reader's understanding (for example, a modified client was used), write "this document does not cover X". Never write a contradicting sentence.
5. **No authorship claims.** If AI tool use is not disclosed, do not write "I built it myself", "I verified it myself", or "on my own". Commit co-author trailers and commit messages are public records and follow the same decision. Commits already pushed cannot be changed without rewriting history; report the fact to the user.
6. When reviewer D finds a new way of saying the same thing, add it to `forbidden.txt`.

## 7. Depth for risky descriptions

The following can read as a bypass or unlock method once the order is complete. Ask the user "is this level acceptable?" before writing; without an explicit yes, report only the outcome.

- Steps for breaking a protection or encryption, or for reversing obfuscation.
- The modification made to a tampered client.
- Interception setup (domain, port, certificate, rooting) collected in one document.
- A cluster of tool names (decompile, hooking, rooting) with no explanation of use. Unexplained tool names also read as posturing.
- Protocol formats and client timeout values used for compatibility, unless the story needs them; otherwise write "within tens of seconds".

Legal judgment is not this skill's job. Put anything that needs it on the decision list for the user.
