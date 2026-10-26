# Facts ledger

The only source for numbers and claims used in the README and both maps. One row per fact.

| Key | Confirmed wording | Wrong wordings | Evidence |
|---|---|---|---|
| Example: tool introduction point | commit 92 | commit 101; commit 100; re:10[0-9] | `git rev-list --count <sha>` |
| Example: restored sources | 4,365 of 4,369 entries | 4,369 of 4,369 | `<command>` |

Rules:

- **Confirmed wording** is the exact text the documents must use. `check_ledger.py` counts it per file, so a fact missing from one document is visible.
- **Wrong wordings** are variants that must never appear, separated by `;`. A variant starting with `re:` is a regular expression. Any hit is an error.
- **Evidence** is the command or source that produced the value. Never copy a value from another document.
- Values with different units get different rows.
- A number that is not in this table must not appear in any document.
- A claim that cannot be verified is recorded as `Unverified` in the documents, not invented here.
