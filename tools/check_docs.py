#!/usr/bin/env python3
"""Consistency checks for the three skills.

Usage:
  python tools/check_docs.py

Checks:
  - no Hangul characters in skill files, README, tests, or tools
  - every [[step:<id>]] reference has a matching "## step:<id>" heading in pipeline.md
  - the two copies of references/format.md are identical
  - every references/, templates/, and scripts/ path mentioned in the portfolio
    SKILL.md or pipeline.md exists
  - no references to files that were removed (structure-map-public.md,
    structure-map-showcase.md, verify_map.py)
  - the README section ids in each template match templates/sections.json

Exit code 1 on any failure.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
PORTFOLIO = SKILLS / "portfolio-readme"
HANGUL = re.compile(r"[\uac00-\ud7a3]")
STEP_HEADING = re.compile(r"^## step:([a-z0-9-]+)", re.M)
STEP_REF = re.compile(r"\[\[step:([a-z0-9-]+)\]\]")
PATH_REF = re.compile(r"(?:references|templates|scripts)/[A-Za-z0-9._/-]+")
REMOVED = ("structure-map-public.md", "structure-map-showcase.md", "verify_map.py")
BEGIN = re.compile(r"portfolio-readme:begin\s+([\w-]+)")


def text_files():
    for base in (SKILLS, ROOT / "tests", ROOT / "tools"):
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.suffix in (".md", ".py", ".json", ".txt", ".yml"):
                yield path
    yield ROOT / "README.md"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    problems = []

    for path in text_files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.split("\n"), 1):
            if HANGUL.search(line):
                problems.append(f"non-English characters: {path.relative_to(ROOT)}:{number}")
                break

    pipeline = (PORTFOLIO / "references" / "pipeline.md").read_text(encoding="utf-8")
    steps = set(STEP_HEADING.findall(pipeline))
    references = set()
    for path in SKILLS.rglob("*.md"):
        references.update(STEP_REF.findall(path.read_text(encoding="utf-8")))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    references.update(STEP_REF.findall(readme))
    for step in sorted(references - steps):
        problems.append(f"undefined step reference: [[step:{step}]]")
    for step in sorted(steps - references):
        problems.append(f"step never referenced: [[step:{step}]]")

    writer_format = (SKILLS / "analysis-md-writer" / "references" / "format.md").read_text(encoding="utf-8")
    markmap_format = (SKILLS / "analysis-md-markmap" / "references" / "format.md").read_text(encoding="utf-8")
    if writer_format != markmap_format:
        problems.append("references/format.md differs between analysis-md-writer and analysis-md-markmap")

    for document in (PORTFOLIO / "SKILL.md", PORTFOLIO / "references" / "pipeline.md"):
        text = document.read_text(encoding="utf-8")
        for match in PATH_REF.findall(text):
            cleaned = match.rstrip(".,)`")
            if not (PORTFOLIO / cleaned).exists():
                problems.append(f"missing path in {document.name}: {cleaned}")

    for path in SKILLS.rglob("*"):
        if path.is_file() and path.suffix in (".md", ".py"):
            text = path.read_text(encoding="utf-8", errors="replace")
            for removed in REMOVED:
                if removed in text:
                    problems.append(f"stale reference to removed file {removed}: {path.relative_to(ROOT)}")

    sections = json.loads((PORTFOLIO / "templates" / "sections.json").read_text(encoding="utf-8"))
    for mode in ("public", "showcase"):
        template = PORTFOLIO / "templates" / f"README-{mode}.md"
        ids = BEGIN.findall(template.read_text(encoding="utf-8"))
        expected = sections["modes"][mode]["order"]
        if ids != expected:
            problems.append(f"{template.name} section ids do not match sections.json ({mode})")

    if problems:
        for problem in problems:
            print("ERROR", problem)
        print(f"\nRESULT: FAIL ({len(problems)} problem(s))")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
