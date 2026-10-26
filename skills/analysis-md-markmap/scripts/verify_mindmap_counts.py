#!/usr/bin/env python3
"""Check that a markmap source keeps every file, core item, paragraph and detail entry
from the analysis document it was built from.

Usage:
  python verify_mindmap_counts.py <analysis.md> <mindmap-src.md> [--json out.json]

Exit code 1 if any count differs or the converted file contains a file that the source
does not. Counts are per file section, keyed by basename.

Counts only: a paragraph replaced by an equally counted node will still pass, so spot-check
the wording of the labels you edited.
"""
import argparse
import json
import re
import sys


def basename(path):
    return re.split(r"[\\/]", path.strip("`"))[-1]


def analysis_counts(path):
    lines = open(path, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
    result, duplicates = {}, []
    current = None
    in_details = False
    previous_blank = True
    for line in lines:
        if line.startswith("### File:"):
            match = re.search(r"`([^`]+)`", line)
            key = basename(match.group(1)) if match else basename(line.split("File:")[1].split("(")[0])
            if key in result:
                duplicates.append(key)
            current = key
            result[key] = {"core": 0, "paras": 0, "details": 0}
            in_details = False
            previous_blank = True
            continue
        if line.startswith("## ") or line.startswith("# "):
            current = None
            continue
        if current is None:
            continue
        if line.startswith("<details>"):
            in_details = True
            continue
        if line.startswith("</details>"):
            in_details = False
            continue
        if in_details:
            if line.startswith("- "):
                result[current]["details"] += 1
            continue
        if line.startswith("#### "):
            result[current]["core"] += 1
            previous_blank = True
            continue
        if line.startswith("---"):
            previous_blank = True
            continue
        if not line.strip():
            previous_blank = True
            continue
        if line.startswith(("**Core", "**Role")):
            previous_blank = True
            continue
        if result[current]["core"] > 0 and previous_blank and not line.startswith(("```", "|")):
            result[current]["paras"] += 1
        previous_blank = False
    return result, duplicates


def mindmap_counts(path):
    lines = open(path, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
    result = {}
    current = None
    mode = None
    for line in lines:
        if line.startswith("### File:"):
            match = re.search(r"`([^`]+)`", line)
            key = basename(match.group(1)) if match else basename(line.split("File:")[1].split("(")[0].strip())
            current = key
            result[key] = {"core": 0, "paras": 0, "details": 0}
            mode = None
            continue
        if line.startswith("## ") or line.startswith("# "):
            current = None
            continue
        if current is None:
            continue
        if line.startswith("- Core"):
            mode = "core"
            continue
        if line.startswith("- Details"):
            mode = "detail"
            continue
        if line.startswith("  - ") and mode == "core":
            result[current]["core"] += 1
        elif line.startswith("  - ") and mode == "detail":
            result[current]["details"] += 1
        elif line.startswith("    - ") and mode == "core":
            result[current]["paras"] += 1
    return result


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("source")
    parser.add_argument("converted")
    parser.add_argument("--json", dest="json_path")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    source, duplicates = analysis_counts(args.source)
    converted = mindmap_counts(args.converted)

    bad = 0
    print(f"{'file':40} {'core':>12} {'paras':>14} {'details':>14}")
    for name, expected in source.items():
        actual = converted.get(name)
        if actual is None:
            print(f"{name[:40]:40} MISSING in the converted file")
            bad += 1
            continue
        same = all(expected[key] == actual[key] for key in ("core", "paras", "details"))
        flag = "" if same else "  <-- MISMATCH"
        if not same:
            bad += 1
        print(
            f"{name[:40]:40} {expected['core']:>5}/{actual['core']:<6} "
            f"{expected['paras']:>6}/{actual['paras']:<7} "
            f"{expected['details']:>6}/{actual['details']:<7}{flag}"
        )

    extra = sorted(set(converted) - set(source))
    for name in extra:
        print(f"{name[:40]:40} EXTRA in the converted file")
        bad += 1
    for name in sorted(set(duplicates)):
        print(f"WARN duplicate basename in the source, counts are ambiguous: {name}")

    result = {"source": source, "converted": converted, "extra": extra, "mismatches": bad}
    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(result, handle, ensure_ascii=False, indent=2)

    print("\nOK: all counts match." if bad == 0 else f"\n{bad} file(s) differ. Fix before reporting.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
