#!/usr/bin/env python3
"""Check a portfolio README or markmap source for hard style errors and count machine-writing signals.

Usage:
  python check_style.py <file.md> [<file.md> ...] [--mode public|showcase] [--json counts.json]

Files named README*.md are checked as READMEs; every other .md as a markmap source.
Node rules: references/map-rules.md. Writing rules: references/writing-guide.md.
Errors exit 1 and name their line. Warnings are counted and judged one by one.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checks.style import check  # noqa: E402


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("files", nargs="+")
    parser.add_argument("--json", dest="json_path")
    parser.add_argument(
        "--mode",
        choices=["showcase", "public"],
        default="showcase",
        help="showcase: file names and local paths are banned (default). public: allowed.",
    )
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    total_errors = 0
    all_counts = {}
    for path in args.files:
        errors, warns, counts = check(path, args.mode)
        print(f"== {path}")
        for error in errors:
            print("ERROR", error)
        for warning in warns:
            print("WARN ", warning)
        print("counts:", ", ".join(f"{key}={value}" for key, value in counts.items()))
        total_errors += len(errors)
        all_counts[path] = counts
    if args.json_path:
        Path(args.json_path).write_text(
            json.dumps(all_counts, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    print(f"\nRESULTS: {total_errors} error(s)")
    print("PASS: no hard style errors." if not total_errors else "FAIL: fix every ERROR.")
    sys.exit(1 if total_errors else 0)


if __name__ == "__main__":
    main()
