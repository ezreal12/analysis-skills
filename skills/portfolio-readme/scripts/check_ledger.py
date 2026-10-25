#!/usr/bin/env python3
"""Check that every number and claim in the README and maps follows the facts ledger.

Usage:
  python check_ledger.py <facts-ledger.md> <file> [<file> ...]

The ledger is a Markdown table, one fact per row:

  | 키 | 확정 표기 | 틀린 표기 | 근거 |
  |---|---|---|---|
  | 도구 도입 시점 | 92번째 커밋 | 101번째; 100번째 커밋; re:10[0-9]번째 커밋 | git rev-list --count <sha> |

- 확정 표기: the text the documents should use. Counted per file so that a fact missing
  from one document shows up.
- 틀린 표기: variants that must not appear, separated by ';'. A variant starting with
  're:' is a regular expression. These are the wrong values and wrong wordings that were
  found in earlier drafts. Any hit is an ERROR.
Every file is scanned as text (HTML pages are decoded first). The ledger exists because
the same number is written in the README and in two maps, and a fix in one place left the
old value in the others.
"""
import argparse
import html
import re
import sys
from pathlib import Path


def load(path):
    rows = []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln.startswith("|") or re.match(r"^\|[\s:|-]+\|$", ln):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) < 3 or cells[0] in ("키", "key", "Key"):
            continue
        wrong = [w.strip() for w in cells[2].split(";") if w.strip() and w.strip() != "-"]
        rows.append({"key": cells[0], "canon": cells[1], "wrong": wrong, "evidence": cells[3] if len(cells) > 3 else ""})
    return rows


def text_of(path):
    t = Path(path).read_text(encoding="utf-8", errors="replace")
    if Path(path).suffix.lower() in (".html", ".htm"):
        t = html.unescape(t.replace("\\n", "\n").replace('\\"', '"'))
        t = re.sub(r"<[^>]+>", " ", t)
    return t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ledger")
    ap.add_argument("files", nargs="+")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    rows = load(a.ledger)
    if not rows:
        sys.exit("ledger has no rows. Fill the table first")
    texts = {f: text_of(f) for f in a.files}
    errors = 0
    print("fact".ljust(30), *[Path(f).name[:14].ljust(14) for f in a.files], sep=" ")
    for r in rows:
        counts = []
        for f, t in texts.items():
            counts.append(str(t.count(r["canon"])).ljust(14) if r["canon"] and r["canon"] != "-" else "-".ljust(14))
            for w in r["wrong"]:
                rx = re.compile(w[3:]) if w.startswith("re:") else re.compile(re.escape(w))
                for m in rx.finditer(t):
                    ln = t.count("\n", 0, m.start()) + 1
                    print(f"ERROR {r['key']}: wrong value '{m.group(0)}' in {Path(f).name}:{ln} (expected '{r['canon']}')")
                    errors += 1
        print(r["key"][:30].ljust(30), *counts, sep=" ")
    never = [r["key"] for r in rows if r["canon"] not in ("", "-") and not any(r["canon"] in t for t in texts.values())]
    if never:
        print("\nINFO: ledger entries whose confirmed wording appears in no file:", ", ".join(never))
    print(f"\nSummary: {errors} error(s)")
    print("OK: no wrong values." if not errors else "FAIL: replace every wrong value with the ledger wording.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
