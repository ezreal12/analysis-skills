#!/usr/bin/env python3
"""Check that every number and claim in the README and maps follows the facts ledger.

Usage:
  python check_ledger.py <facts-ledger.md> <file> [<file> ...] [--numbers]

The ledger is a Markdown table, one fact per row:

  | Key | Confirmed wording | Wrong wordings | Evidence |
  |---|---|---|---|
  | Tool introduction point | commit 92 | commit 101; commit 100; re:10[0-9] | git rev-list --count <sha> |

- Confirmed wording: the text the documents must use. Counted per file, so a fact
  missing from one document is visible.
- Wrong wordings: variants that must not appear, separated by ';'. A variant starting
  with 're:' is a regular expression. Any hit is an error.
- --numbers reports numbers in the documents that appear nowhere in the ledger. These
  are warnings: judge each one.

Exit code 1 when an error is found.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checks.common import text_of  # noqa: E402

NUMBER = re.compile(r"(?<![\w.])\d{3,}(?:[.,]\d+)*(?![\w.])")


def load(path):
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("|") or re.match(r"^\|[\s:|-]+\|$", line):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 3 or cells[0].lower() in ("key", "fact"):
            continue
        wrong = [item.strip() for item in cells[2].split(";") if item.strip() and item.strip() != "-"]
        rows.append({
            "key": cells[0],
            "canon": cells[1],
            "wrong": wrong,
            "evidence": cells[3] if len(cells) > 3 else "",
        })
    return rows


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("ledger")
    parser.add_argument("files", nargs="+")
    parser.add_argument("--numbers", action="store_true", help="warn about numbers absent from the ledger")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    rows = load(args.ledger)
    if not rows:
        sys.exit("ledger has no rows. Fill the table first")

    texts = {path: text_of(path) for path in args.files}
    errors = 0
    print("fact".ljust(30), *[Path(path).name[:14].ljust(14) for path in args.files], sep=" ")
    for row in rows:
        counts = []
        for path, text in texts.items():
            counts.append(
                str(text.count(row["canon"])).ljust(14)
                if row["canon"] and row["canon"] != "-"
                else "-".ljust(14)
            )
            for wrong in row["wrong"]:
                regex = re.compile(wrong[3:]) if wrong.startswith("re:") else re.compile(re.escape(wrong))
                for match in regex.finditer(text):
                    line = text.count("\n", 0, match.start()) + 1
                    print(
                        f"ERROR {row['key']}: wrong value '{match.group(0)}' in "
                        f"{Path(path).name}:{line} (expected '{row['canon']}')"
                    )
                    errors += 1
        print(row["key"][:30].ljust(30), *counts, sep=" ")

    never = [
        row["key"]
        for row in rows
        if row["canon"] not in ("", "-") and not any(row["canon"] in text for text in texts.values())
    ]
    if never:
        print("\nINFO: ledger entries whose confirmed wording appears in no file:", ", ".join(never))

    if args.numbers:
        known = " ".join(
            [row["canon"] for row in rows] + [wrong for row in rows for wrong in row["wrong"]]
        )
        for path, text in texts.items():
            for match in NUMBER.finditer(text):
                if match.group(0) not in known:
                    line = text.count("\n", 0, match.start()) + 1
                    print(f"WARN number not in the ledger: '{match.group(0)}' in {Path(path).name}:{line}")

    print(f"\nRESULTS: {errors} error(s)")
    print("PASS: no wrong values." if not errors else "FAIL: replace every wrong value with the ledger wording.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
