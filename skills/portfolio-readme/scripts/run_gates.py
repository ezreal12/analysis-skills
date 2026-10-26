#!/usr/bin/env python3
"""One gate for the portfolio documents: style, ledger, forbidden topics.

Usage:
  python run_gates.py <file.md> [<file.md> ...] [--mode public|showcase]
                      [--ledger facts-ledger.md] [--forbidden forbidden.txt]
                      [--json result.json]

Stages run in a fixed order and the script stops at the first failing stage:
  1. style and node shape   (check_style, on every given file)
  2. facts ledger           (check_ledger, on every given file)
  3. forbidden topics       (check_forbidden, on every given file)

Use this instead of running the checks by hand so the order cannot be skipped.
Exit code 1 when any stage fails.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from checks.style import check  # noqa: E402


def run(script, *args):
    command = [sys.executable, str(HERE / script), *[str(arg) for arg in args]]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    return result.returncode, (result.stdout or "") + (result.stderr or "")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("files", nargs="+")
    parser.add_argument("--mode", choices=["showcase", "public"], default="showcase")
    parser.add_argument("--ledger")
    parser.add_argument("--forbidden")
    parser.add_argument("--json", dest="json_path")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    files = [str(Path(path)) for path in args.files]
    report = {"files": files, "mode": args.mode, "stages": {}}
    failed = False

    print("[1/3] style and node shape")
    style_errors = 0
    for path in files:
        errors, warns, counts = check(path, args.mode)
        print(f"== {path}")
        for error in errors:
            print("ERROR", error)
        if warns:
            print(f"WARN  {len(warns)} warning(s); judge each one")
        structural = {
            key: counts[key]
            for key in (
                "one_child_nodes", "nodes_without_detail", "leaf_detail_under_3",
                "internal_detail_under_2", "thin_leaf_detail", "leaves_without_reference",
                "leaves_without_concrete_value", "detail_one_child_links", "child_list_lines",
                "navigation_only_refs", "disguised_child_listing", "unverified_leaves",
                "generated_nodes", "max_bullet_depth",
            )
            if key in counts
        }
        print("structural:", ", ".join(f"{key}={value}" for key, value in structural.items()))
        style_errors += len(errors)
    print(f"Summary: {style_errors} error(s)")
    report["stages"]["style"] = {"errors": style_errors}
    if style_errors:
        failed = True

    if not failed and args.ledger:
        print("\n[2/3] facts ledger")
        code, text = run("check_ledger.py", args.ledger, *files, "--numbers")
        print(text.strip()[:4000])
        report["stages"]["ledger"] = {"exit": code}
        if code != 0:
            failed = True
    else:
        print("\n[2/3] facts ledger: " + ("skipped (earlier stage failed)" if failed else "skipped (no --ledger)"))

    if not failed and args.forbidden:
        print("\n[3/3] forbidden topics")
        code, text = run("check_forbidden.py", args.forbidden, *files)
        print(text.strip()[:4000])
        report["stages"]["forbidden"] = {"exit": code}
        if code != 0:
            failed = True
    else:
        print("\n[3/3] forbidden topics: " + ("skipped (earlier stage failed)" if failed else "skipped (no --forbidden)"))

    report["result"] = "FAIL" if failed else "PASS"
    if args.json_path:
        Path(args.json_path).write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    print("\nRESULT:", report["result"])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
