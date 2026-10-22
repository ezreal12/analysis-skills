#!/usr/bin/env python3
"""Structural check for an analysis Markdown document written with analysis-md-writer.

Usage:
  python check_analysis_md.py <analysis.md> [inventory.txt]

inventory.txt (optional): one source file path per line (the full scope of the analysis).
Every path in it must be cited by basename somewhere in the document.
"""
import os
import re
import sys

BACKTICK_PATH = re.compile(r"`([A-Za-z]:\\[^`\s]+?|/[^`\s]+?)(?::\d+)?`")
FILE_HEAD = re.compile(r"^### 파일: `([^`]+)`")
CORE_HEAD = re.compile(r"^#### ")
DETAILS_OPEN = "<details>"
DETAILS_CLOSE = "</details>"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    md_path = sys.argv[1]
    inventory = sys.argv[2] if len(sys.argv) > 2 else None
    text = open(md_path, encoding="utf-8").read()
    lines = text.split("\n")
    problems = []

    if not text.startswith("---\n"):
        problems.append("front matter (---) is missing at the top")
    else:
        fm_end = text.find("\n---", 4)
        fm = text[4:fm_end] if fm_end != -1 else ""
        if not re.search(r"^title:\s*\S", fm, re.M):
            problems.append("front matter has no title")

    files = []
    current = None
    for i, line in enumerate(lines, 1):
        m = FILE_HEAD.match(line)
        if m:
            current = {"path": m.group(1), "line": i, "core": [], "details_blocks": 0, "has_role": False}
            files.append(current)
            continue
        if current is None:
            continue
        if line.startswith("**역할:**"):
            current["has_role"] = True
        if CORE_HEAD.match(line):
            current["core"].append({"title": line[5:].strip(), "line": i, "paras": 0})
        if line.strip() == DETAILS_OPEN:
            current["details_blocks"] += 1

    for f in files:
        if not f["has_role"]:
            problems.append(f"line {f['line']}: '{f['path']}' has no **역할:** paragraph")
        if not f["core"]:
            problems.append(f"line {f['line']}: '{f['path']}' has no core ('####') items")
        if f["details_blocks"] == 0:
            problems.append(f"line {f['line']}: '{f['path']}' has no <details> detail block (add one or justify none)")
        for item in f["core"]:
            body = []
            j = item["line"]
            while j < len(lines) and not lines[j].startswith("#") and lines[j].strip() != DETAILS_OPEN:
                body.append(lines[j])
                j += 1
            paras = [b for b in "\n".join(body).split("\n\n") if b.strip() and not b.startswith("**")]
            if len(paras) < 2:
                problems.append(f"line {item['line']}: core item '{item['title'][:50]}' has {len(paras)} paragraph(s); expected 3-6 explanatory paragraphs")

    missing_paths = []
    for m in BACKTICK_PATH.finditer(text):
        p = m.group(1)
        if not os.path.exists(p.replace("/", os.sep)):
            missing_paths.append(p)
    for p in sorted(set(missing_paths)):
        problems.append(f"cited absolute path does not exist: {p}")

    if inventory:
        wanted = [l.strip() for l in open(inventory, encoding="utf-8") if l.strip()]
        for p in wanted:
            base = re.split(r"[\\/]", p)[-1]
            if base not in text:
                problems.append(f"inventory file never mentioned: {base}")

    print(f"file sections: {len(files)}")
    print(f"core items:    {sum(len(f['core']) for f in files)}")
    print(f"detail blocks: {sum(f['details_blocks'] for f in files)}")
    if problems:
        print(f"\n{len(problems)} problem(s):")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("\nOK: structure, paths and inventory coverage look right.")


if __name__ == "__main__":
    main()
