#!/usr/bin/env python3
"""Structural checker for an analysis document written with analysis-md-writer.

Usage:
  python check_analysis_md.py <analysis.md> [inventory.txt] [--json out.json]

Checks:
  - YAML front matter with title, description, analysis_format: 2 and target_root
  - one section per source file, with **Role:**, the core marker, at least one
    core item, and either a <details> block or an explicit "all of it is core"
  - every core item has 2 to 6 explanatory paragraphs
  - every section path and cited absolute path exists and stays inside target_root
  - no duplicate section path
  - inventory: every listed file is mentioned, and counts match the sections

Exit code 1 when any error is reported, 2 on usage error.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
FILE_HEAD = re.compile(r"^### File: `([^`]+)`(?:\s*\(([^)]*)\))?\s*$")
CORE_HEAD = re.compile(r"^#### ")
DETAILS_OPEN = "<details>"
CITED_PATH = re.compile(r"`([A-Za-z]:[\\/][^`\s]+|/[^`\s]+)`")
FORMAT_VERSION = "2"


def read_front_matter(text):
    match = FRONT.match(text)
    return match.group(1) if match else None


def front_value(front, key):
    match = re.search(rf"^{re.escape(key)}:\s*(.+?)\s*$", front, re.M)
    if not match:
        return None
    value = match.group(1).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value.strip("`").strip()


def is_within(path, root):
    try:
        candidate = Path(os.path.normcase(os.path.abspath(path)))
        base = Path(os.path.normcase(os.path.abspath(root)))
        candidate.relative_to(base)
        return True
    except ValueError:
        return False


def core_paragraphs(lines, start):
    """Blocks of explanatory prose under a core heading, in document order."""
    body = []
    for line in lines[start:]:
        if line.startswith("#") or line.strip() == DETAILS_OPEN or line.strip() == "---":
            break
        body.append(line)
    blocks, current = [], []
    for line in body:
        if line.strip() == "":
            if current:
                blocks.append(current)
                current = []
        else:
            current.append(line.strip())
    if current:
        blocks.append(current)
    counted = []
    for block in blocks:
        first = block[0]
        if first.startswith(("**", "|", ">", "- ", "* ", "<", "```")):
            continue
        counted.append(" ".join(block))
    return counted


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("document")
    parser.add_argument("inventory", nargs="?")
    parser.add_argument("--json", dest="json_path")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    text = Path(args.document).read_text(encoding="utf-8").replace("\r\n", "\n")
    lines = text.split("\n")
    errors, warnings = [], []

    front = read_front_matter(text)
    target_root = None
    if front is None:
        errors.append("front matter (---) is missing at the top")
    else:
        if not front_value(front, "title"):
            errors.append("front matter has no title")
        if not front_value(front, "description"):
            errors.append("front matter has no description")
        version = front_value(front, "analysis_format")
        if version != FORMAT_VERSION:
            errors.append(
                f"analysis_format must be {FORMAT_VERSION} (found: {version or 'missing'})"
            )
        target_root = front_value(front, "target_root")
        if not target_root:
            errors.append("front matter has no target_root")
        elif not Path(target_root).is_dir():
            errors.append(f"target_root is not a directory: {target_root}")
            target_root = None

    files = []
    current = None
    for index, line in enumerate(lines):
        match = FILE_HEAD.match(line)
        if match:
            current = {
                "path": match.group(1),
                "line": index + 1,
                "role": "",
                "core": [],
                "details": 0,
                "has_core_marker": False,
            }
            files.append(current)
            continue
        if current is None:
            continue
        if line.startswith("**Role:**"):
            current["role"] = line[len("**Role:**") :].strip()
        if line.strip() == "**Core — what you must know**":
            current["has_core_marker"] = True
        if CORE_HEAD.match(line):
            current["core"].append({"title": line[5:].strip(), "line": index + 1})
        if line.strip() == DETAILS_OPEN:
            current["details"] += 1

    if not files:
        errors.append("no file section found ('### File: `path` (N lines)')")

    seen = {}
    for entry in files:
        path = entry["path"]
        where = f"line {entry['line']}: {path}"
        if not entry["role"]:
            errors.append(f"{where}: no **Role:** line")
        if not entry["has_core_marker"]:
            errors.append(f"{where}: no '**Core — what you must know**' marker")
        if not entry["core"]:
            errors.append(f"{where}: no core item ('#### ')")
        all_core = "all of it is core" in entry["role"].lower()
        if entry["details"] == 0 and not all_core:
            errors.append(
                f"{where}: no <details> block (add one, or write 'All of it is core' in Role)"
            )
        for item in entry["core"]:
            paras = core_paragraphs(lines, item["line"])
            if len(paras) < 2:
                errors.append(
                    f"line {item['line']}: core item '{item['title'][:60]}' has "
                    f"{len(paras)} paragraph(s); needs 2 to 6"
                )
            elif len(paras) > 6:
                warnings.append(
                    f"line {item['line']}: core item '{item['title'][:60]}' has "
                    f"{len(paras)} paragraphs; split it or move part to details"
                )
        key = os.path.normcase(os.path.abspath(path))
        if key in seen:
            errors.append(
                f"line {entry['line']}: duplicate section for {path} (first at line {seen[key]})"
            )
        else:
            seen[key] = entry["line"]
        if not (re.match(r"^[A-Za-z]:[\\/]", path) or path.startswith("/")):
            errors.append(f"{where}: section path is not absolute")
        if not os.path.exists(path):
            errors.append(f"{where}: section path does not exist")
        elif target_root and not is_within(path, target_root):
            errors.append(f"{where}: section path is outside target_root ({target_root})")

    cited = sorted({match.group(1) for match in CITED_PATH.finditer(text)})
    for path in cited:
        if not os.path.exists(path.replace("/", os.sep)):
            errors.append(f"cited absolute path does not exist: {path}")
        elif target_root and not is_within(path, target_root):
            errors.append(f"cited path is outside target_root ({target_root}): {path}")

    if args.inventory:
        wanted = [
            line.strip()
            for line in Path(args.inventory).read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        section_basenames = [os.path.basename(entry["path"].replace("\\", "/")) for entry in files]
        wanted_basenames = [os.path.basename(path.replace("\\", "/")) for path in wanted]
        for name in wanted_basenames:
            if name not in text:
                errors.append(f"inventory file never mentioned: {name}")
        if len(wanted_basenames) != len(section_basenames):
            errors.append(
                f"inventory has {len(wanted_basenames)} file(s) but the document has "
                f"{len(section_basenames)} file section(s)"
            )
        for name in sorted(set(section_basenames) - set(wanted_basenames)):
            errors.append(f"file section not present in the inventory: {name}")

    result = {
        "document": str(Path(args.document).resolve()),
        "target_root": target_root,
        "file_sections": len(files),
        "core_items": sum(len(entry["core"]) for entry in files),
        "detail_blocks": sum(entry["details"] for entry in files),
        "errors": errors,
        "warnings": warnings,
    }

    print(f"file sections: {len(files)}")
    print(f"core items:    {result['core_items']}")
    print(f"detail blocks: {result['detail_blocks']}")
    if target_root:
        print(f"target root:   {target_root}")
    for warning in warnings:
        print(f"WARN  {warning}")
    if args.json_path:
        Path(args.json_path).write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    if errors:
        print(f"\n{len(errors)} problem(s):")
        for error in errors:
            print(f"  - {error}")
        sys.exit(1)
    print("\nOK: structure, paths, root, and inventory coverage look right.")


if __name__ == "__main__":
    main()
