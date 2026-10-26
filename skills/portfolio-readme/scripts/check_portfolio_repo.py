#!/usr/bin/env python3
"""Check a portfolio repository working copy before it is pushed.

Usage:
  python check_portfolio_repo.py <repo_dir> --mode public|showcase
                                 [--pages-url https://owner.github.io/repo/] [--forbid TEXT ...]
                                 [--local-root PATH ...]

Errors (exit 1):
  - README.md missing, or a section marker pair missing, duplicated, unknown, or out of order
  - a required section is empty
  - template placeholders or unfinished wording in visible text
  - a leftover template mode marker (`<!-- mode:`)
  - a mermaid block, or a markmap copy (image or .md) anywhere in the repository
  - docs/markmap/ holding anything but one page pair, process.html + structure.html
    (interviewer.html + onboarding.html is accepted for earlier portfolios)
  - a reader role in the text of a map link
  - the maps section not linking both pages through absolute https URLs (under --pages-url)
  - a local path in README.md or the map pages
  - any --forbid text (for example the source repository URL in showcase mode)

The run and extra sections hold text moved verbatim from the old README, so they are
checked only for leftover placeholders, and code is skipped everywhere.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checks.common import FENCE, HOME_PATH, INLINE, COMMENT  # noqa: E402
from checks.patterns import PERSONA, UNFINISHED  # noqa: E402

SKILL_ROOT = Path(__file__).resolve().parents[1]
SECTIONS = json.loads((SKILL_ROOT / "templates" / "sections.json").read_text(encoding="utf-8"))
BEGIN = re.compile(r"<!--\s*portfolio-readme:begin\s+([\w-]+)\s*-->")
END = re.compile(r"<!--\s*portfolio-readme:end\s+([\w-]+)\s*-->")
MODE_MARKER = re.compile(r"<!--\s*mode:")
VERBATIM = ("run", "extra")
PAIRS = (("process.html", "structure.html"), ("interviewer.html", "onboarding.html"))


def local_path_in(text, roots):
    match = HOME_PATH.search(text)
    if match:
        return match.group(0)
    low = text.lower()
    for root in roots:
        for value in {root.lower(), root.lower().replace("\\", "/"), root.lower().replace("/", "\\")}:
            if value and value in low:
                return root
    return None


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("repo")
    parser.add_argument("--mode", required=True, choices=["public", "showcase"])
    parser.add_argument("--pages-url")
    parser.add_argument("--forbid", action="append", default=[])
    parser.add_argument("--local-root", action="append", default=[])
    args = parser.parse_args()

    roots = [str(Path(root).resolve()) for root in args.local_root]
    repo = Path(args.repo).resolve()
    errors, warns = [], []
    readme_path = repo / "README.md"
    if not readme_path.exists():
        sys.exit(f"ERROR: {readme_path} not found")
    readme = readme_path.read_text(encoding="utf-8")

    config = SECTIONS["modes"][args.mode]
    expected = config["order"]
    required = set(config["required"])

    begins = [(match.group(1), match.start(), match.end()) for match in BEGIN.finditer(readme)]
    ends = [(match.group(1), match.start()) for match in END.finditer(readme)]
    found_ids = [item[0] for item in begins]
    for section in expected:
        begin_count = found_ids.count(section)
        end_count = [item[0] for item in ends].count(section)
        if begin_count != 1 or end_count != 1:
            errors.append(f"section '{section}': begin x{begin_count}, end x{end_count} (need exactly one pair)")
    extra_ids = [section for section in found_ids if section not in expected]
    if extra_ids:
        errors.append(f"unknown section ids for mode {args.mode}: {extra_ids}")
    present = [section for section in found_ids if section in expected]
    if present != [section for section in expected if section in present]:
        errors.append(f"sections out of order: {present}")

    bodies, spans = {}, {}
    for section, _, begin_end in begins:
        end = next((start for other, start in ends if other == section and start > begin_end), None)
        if end is not None:
            bodies[section] = COMMENT.sub("", readme[begin_end:end]).strip()
            spans[section] = (begin_end, end)
    for section in expected:
        if section not in bodies:
            continue
        if section in required and not bodies[section]:
            errors.append(f"required section '{section}' is empty")
        elif not bodies[section] and section not in ("video", "extra"):
            warns.append(f"section '{section}' is empty (hidden). Make sure pending.md lists it.")

    generated = readme
    for start, end in sorted((spans[section] for section in VERBATIM if section in spans), reverse=True):
        generated = generated[:start] + "\n" * readme[start:end].count("\n") + generated[end:]
    generated = INLINE.sub("", FENCE.sub("", COMMENT.sub("", generated)))
    for line in generated.splitlines():
        match = UNFINISHED.search(line)
        if match:
            errors.append(f"README visible text has unfinished wording '{match.group(0)}': {line.strip()[:100]}")
    for section in VERBATIM:
        if "{{" in bodies.get(section, ""):
            errors.append(f"section '{section}' still holds the template placeholder")
    if MODE_MARKER.search(readme):
        errors.append("README contains a leftover template mode marker ('<!-- mode:')")
    if re.search(r"^\s*```+\s*mermaid", readme, re.M | re.I):
        errors.append("README contains a mermaid block (not allowed: markmap via Pages only)")
    if re.search(r"!\[[^\]]*\]\([^)]*markmap[^)]*\)|<img[^>]+markmap", readme, re.I):
        errors.append("README embeds a markmap image (not allowed: link to the Pages page)")
    if args.mode == "showcase" and re.search(r"^\s*```", readme, re.M):
        warns.append("showcase README has a code block. Keep it only if it is not source code.")

    map_dir = repo / "docs" / "markmap"
    pages = PAIRS[0]
    if map_dir.is_dir():
        available = [pair for pair in PAIRS if any((map_dir / name).exists() for name in pair)]
        if len(available) > 1:
            errors.append("docs/markmap/ mixes two page pairs. Keep one: " + ", ".join(name for pair in available for name in pair))
        pages = available[0] if available else PAIRS[0]
    if not map_dir.is_dir():
        errors.append("docs/markmap/ not found")
    else:
        for path in sorted(map_dir.rglob("*")):
            if path.is_file() and path.name not in pages:
                errors.append(f"docs/markmap/ must hold only {pages}; found {path.relative_to(repo).as_posix()}")
        for name in pages:
            path = map_dir / name
            if not path.exists():
                errors.append(f"docs/markmap/{name} missing")
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if len(text) < 2000 or "markmap" not in text:
                errors.append(f"docs/markmap/{name} does not look like a markmap page ({len(text)} bytes)")
            hit = local_path_in(text, roots)
            if hit:
                errors.append(f"docs/markmap/{name} contains a local path: {hit[:80]}")
            for forbidden in args.forbid:
                if forbidden and forbidden.lower() in text.lower():
                    errors.append(f"docs/markmap/{name} contains forbidden text: {forbidden}")
    for path in repo.rglob("*"):
        if ".git" in path.parts or not path.is_file():
            continue
        low = path.name.lower()
        if "markmap" in low and path.suffix.lower() in (".png", ".svg", ".jpg", ".jpeg", ".md"):
            errors.append(f"markmap copy not allowed in repository: {path.relative_to(repo).as_posix()}")

    maps_body = bodies.get("maps", "")
    for name in pages:
        links = re.findall(r"\]\((\S*markmap/" + re.escape(name) + r")\)", maps_body)
        if not links:
            errors.append(f"maps section has no link to markmap/{name}")
            continue
        for url in links:
            if not url.startswith("https://"):
                errors.append(f"map link must be an absolute https Pages URL: {url}")
            elif args.pages_url and not url.startswith(args.pages_url.rstrip("/") + "/"):
                errors.append(f"map link {url} is not under --pages-url {args.pages_url}")
    for match in re.finditer(r"\[([^\]]+)\]\(\S*markmap/", maps_body):
        if PERSONA.search(match.group(1)):
            errors.append(f"map link text names a reader role: {match.group(1)}. Name the map by the question it answers")
    if not (repo / "docs" / ".nojekyll").exists():
        warns.append("docs/.nojekyll missing. Add an empty file so Pages serves the HTML untouched")

    hit = local_path_in(generated, roots)
    if hit:
        errors.append(f"README contains a local path: {hit[:80]}")
    for forbidden in args.forbid:
        if forbidden and forbidden.lower() in readme.lower():
            errors.append(f"README contains forbidden text: {forbidden}")

    sys.stdout.reconfigure(encoding="utf-8")
    for error in errors:
        print("ERROR", error)
    for warning in warns:
        print("WARN ", warning)
    print(f"\nRESULTS: {len(errors)} error(s), {len(warns)} warning(s)")
    print("PASS: repository is ready to push." if not errors else "FAIL: fix every ERROR before pushing.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
