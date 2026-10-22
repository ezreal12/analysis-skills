#!/usr/bin/env python3
"""Check that a markmap source keeps every file, core item, paragraph and detail
from the analysis Markdown it was built from.

Usage:
  python verify_mindmap_counts.py <analysis.md> <mindmap-src.md>

Exit code 1 if any count differs. Counts are per file section, keyed by basename.
Counts only: a merged paragraph that is replaced by an equally-counted node will
not be caught, so spot-check wording as well.
"""
import re
import sys


def basename(path):
    return re.split(r"[\\/]", path.strip("`"))[-1]


def analysis_counts(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    result = {}
    cur = None
    in_details = False
    prev_blank = True
    for line in lines:
        if line.startswith("### 파일:"):
            m = re.search(r"`([^`]+)`", line)
            key = basename(m.group(1)) if m else basename(line.split("파일:")[1].split("(")[0])
            cur = key
            result[cur] = {"core": 0, "paras": 0, "details": 0}
            in_details = False
            prev_blank = True
            continue
        if line.startswith("## ") or line.startswith("# "):
            cur = None
            continue
        if cur is None:
            continue
        if line.startswith("<details>"):
            in_details = True
            continue
        if line.startswith("</details>"):
            in_details = False
            continue
        if in_details:
            if line.startswith("- "):
                result[cur]["details"] += 1
            continue
        if line.startswith("#### "):
            result[cur]["core"] += 1
            prev_blank = True
            continue
        if line.startswith("---"):
            prev_blank = True
            continue
        if not line.strip():
            prev_blank = True
            continue
        if line.startswith(("**핵심", "**역할")):
            prev_blank = True
            continue
        if result[cur]["core"] > 0 and prev_blank and not line.startswith(("```", "|")):
            result[cur]["paras"] += 1
        prev_blank = False
    return result


def mindmap_counts(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    result = {}
    cur = None
    mode = None
    for line in lines:
        if line.startswith("### 파일:"):
            m = re.search(r"`([^`]+)`", line)
            key = basename(m.group(1)) if m else basename(line.split("파일:")[1].split("(")[0].strip())
            cur = key
            result[cur] = {"core": 0, "paras": 0, "details": 0}
            mode = None
            continue
        if line.startswith("## ") or line.startswith("# "):
            cur = None
            continue
        if cur is None:
            continue
        if line.startswith("- 핵심"):
            mode = "core"
            continue
        if line.startswith("- 세부"):
            mode = "detail"
            continue
        if line.startswith("  - ") and mode == "core":
            result[cur]["core"] += 1
        elif line.startswith("  - ") and mode == "detail":
            result[cur]["details"] += 1
        elif line.startswith("    - ") and mode == "core":
            result[cur]["paras"] += 1
    return result


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    src = analysis_counts(sys.argv[1])
    mm = mindmap_counts(sys.argv[2])
    bad = 0
    print(f"{'file':40} {'core':>12} {'paras':>14} {'details':>14}")
    for name, s in src.items():
        m = mm.get(name)
        if m is None:
            print(f"{name[:40]:40} MISSING in mindmap")
            bad += 1
            continue
        same = all(s[k] == m[k] for k in ("core", "paras", "details"))
        flag = "" if same else "  <-- MISMATCH"
        if not same:
            bad += 1
        print(f"{name[:40]:40} {s['core']:>5}/{m['core']:<6} {s['paras']:>6}/{m['paras']:<7} {s['details']:>6}/{m['details']:<7}{flag}")
    print("\nOK: all counts match." if bad == 0 else f"\n{bad} file(s) differ. Fix before reporting.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
