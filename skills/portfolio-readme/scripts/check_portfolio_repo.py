#!/usr/bin/env python3
"""Check a portfolio repo working copy before it is pushed.

Usage:
  python check_portfolio_repo.py <repo_dir> --mode public|showcase
                                 [--pages-url https://owner.github.io/repo/] [--forbid TEXT ...]

Errors (exit 1):
  - README.md missing, or a section marker pair missing, duplicated or out of order
  - a required section is empty
  - template placeholders ({{ }}) or unfinished wording ([확인 필요], 인터뷰 후, 작성 예정, TBD)
    in the visible text
  - a mermaid block, or a markmap copy (image or .md) anywhere in the repo
  - docs/markmap/ holding anything but one page pair, process.html + structure.html
    (interviewer.html + onboarding.html is accepted for portfolios made earlier),
    or either page of the pair missing or not a markmap page
  - a reader persona (면접관 관점, 신규 합류 개발자 관점) in the text of a map link
  - the maps section not linking both pages through absolute https URLs
    (under --pages-url when given)
  - a local path in README.md or the map pages: a home folder (C:\\Users\\x, /home/x,
    /Users/x) or any --local-root (pass the work folder)
  - any --forbid text (e.g. the original repo URL in showcase mode)
The run and extra sections hold text moved verbatim from the old README, so they are
only checked for leftover template placeholders, and code is skipped everywhere.
Warnings:
  - a code block in a showcase README (allowed only for short step lists that are not code)
  - optional sections left empty (listed so they can be checked against pending.md)
"""
import argparse
import re
import sys
from pathlib import Path

ORDER = ["header", "video", "maps", "overview", "role", "architecture", "tech", "troubleshooting",
         "impact", "quality", "retrospective", "background"]
TAIL = {"public": ["run", "extra"], "showcase": ["source-notice"]}
REQUIRED = {"header", "maps", "overview", "architecture", "background", "run", "source-notice"}
BEGIN = re.compile(r"<!--\s*portfolio-readme:begin\s+([\w-]+)\s*-->")
END = re.compile(r"<!--\s*portfolio-readme:end\s+([\w-]+)\s*-->")
COMMENT = re.compile(r"<!--.*?-->", re.S)
UNFINISHED = re.compile(r"\{\{|\}\}|\[확인 필요|\[추론\]|인터뷰 후 (보완|작성)|작성 예정|\bTBD\b|\bTODO: ?인터뷰")
HOME_PATH = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s]+|(?<![\w.])/(?:Users|home)/[^/\s]+", re.I)
FENCE = re.compile(r"^\s*```.*?^\s*```", re.M | re.S)
INLINE_CODE = re.compile(r"`[^`\n]+`")
VERBATIM = ("run", "extra")
PAIRS = (("process.html", "structure.html"), ("interviewer.html", "onboarding.html"))
PERSONA = re.compile(r"면접관\s*(관점|용|시점)|신규\s*합류\s*(개발자)?\s*(관점|용)")
MAP_PAGES = PAIRS[0]


def local_path_in(text, roots):
    m = HOME_PATH.search(text)
    if m:
        return m.group(0)
    low = text.lower()
    for r in roots:
        for v in {r.lower(), r.lower().replace("\\", "/"), r.lower().replace("/", "\\")}:
            if v and v in low:
                return r
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("--mode", required=True, choices=["public", "showcase"])
    ap.add_argument("--pages-url")
    ap.add_argument("--forbid", action="append", default=[])
    ap.add_argument("--local-root", action="append", default=[])
    a = ap.parse_args()
    roots = [str(Path(r).resolve()) for r in a.local_root]

    repo = Path(a.repo).resolve()
    errors, warns = [], []
    readme_path = repo / "README.md"
    if not readme_path.exists():
        sys.exit(f"ERROR: {readme_path} not found")
    readme = readme_path.read_text(encoding="utf-8")

    # ---- section markers
    expected = ORDER + TAIL[a.mode]
    begins = [(m.group(1), m.start(), m.end()) for m in BEGIN.finditer(readme)]
    ends = [(m.group(1), m.start()) for m in END.finditer(readme)]
    found_ids = [b[0] for b in begins]
    for sid in expected:
        nb = found_ids.count(sid)
        ne = [e[0] for e in ends].count(sid)
        if nb != 1 or ne != 1:
            errors.append(f"section '{sid}': begin x{nb}, end x{ne} (need exactly one pair)")
    extra_ids = [s for s in found_ids if s not in expected]
    if extra_ids:
        errors.append(f"unknown section ids for mode {a.mode}: {extra_ids}")
    present = [s for s in found_ids if s in expected]
    if present != [s for s in expected if s in present]:
        errors.append(f"sections out of order: {present}")

    bodies, spans = {}, {}
    for sid, _, bend in begins:
        e = next((st for eid, st in ends if eid == sid and st > bend), None)
        if e is not None:
            bodies[sid] = COMMENT.sub("", readme[bend:e]).strip()
            spans[sid] = (bend, e)
    for sid in expected:
        if sid not in bodies:
            continue
        if sid in REQUIRED and not bodies[sid]:
            errors.append(f"required section '{sid}' is empty")
        elif not bodies[sid] and sid not in ("video", "extra"):
            warns.append(f"section '{sid}' is empty (hidden). Make sure pending.md lists it.")

    # Text written by this skill: everything except the verbatim sections, minus comments and code.
    generated = readme
    for s, e in sorted((spans[sid] for sid in VERBATIM if sid in spans), reverse=True):
        generated = generated[:s] + "\n" * readme[s:e].count("\n") + generated[e:]
    generated = INLINE_CODE.sub("", FENCE.sub("", COMMENT.sub("", generated)))
    for ln in generated.splitlines():
        m = UNFINISHED.search(ln)
        if m:
            errors.append(f"README visible text has unfinished wording '{m.group(0)}': {ln.strip()[:100]}")
    for sid in VERBATIM:
        if "{{기존 README" in bodies.get(sid, ""):
            errors.append(f"section '{sid}' still holds the template placeholder")
    if re.search(r"^\s*```+\s*mermaid", readme, re.M | re.I):
        errors.append("README contains a mermaid block (not allowed: markmap via Pages only)")
    if re.search(r"!\[[^\]]*\]\([^)]*markmap[^)]*\)|<img[^>]+markmap", readme, re.I):
        errors.append("README embeds a markmap image (not allowed: link to the Pages page instead)")
    if a.mode == "showcase" and re.search(r"^\s*```", readme, re.M):
        warns.append("showcase README has a code block. Keep it only if it is not source code.")

    # ---- map pages
    global MAP_PAGES
    mdir = repo / "docs" / "markmap"
    if mdir.is_dir():
        present = [pr for pr in PAIRS if any((mdir / n).exists() for n in pr)]
        if len(present) > 1:
            errors.append("docs/markmap/ mixes two page pairs. Keep one: " + ", ".join(n for pr in present for n in pr))
        MAP_PAGES = present[0] if present else PAIRS[0]
    if not mdir.is_dir():
        errors.append("docs/markmap/ not found")
    else:
        for f in sorted(mdir.rglob("*")):
            if f.is_file() and f.name not in MAP_PAGES:
                errors.append(f"docs/markmap/ must hold only {MAP_PAGES}; found {f.relative_to(repo).as_posix()}")
        for name in MAP_PAGES:
            f = mdir / name
            if not f.exists():
                errors.append(f"docs/markmap/{name} missing")
                continue
            text = f.read_text(encoding="utf-8", errors="replace")
            if len(text) < 2000 or "markmap" not in text:
                errors.append(f"docs/markmap/{name} does not look like a markmap page ({len(text)} bytes)")
            hit = local_path_in(text, roots)
            if hit:
                errors.append(f"docs/markmap/{name} contains a local path: {hit[:80]}")
            for s in a.forbid:
                if s and s.lower() in text.lower():
                    errors.append(f"docs/markmap/{name} contains forbidden text: {s}")
    for f in repo.rglob("*"):
        if ".git" in f.parts or not f.is_file():
            continue
        low = f.name.lower()
        if "markmap" in low and f.suffix.lower() in (".png", ".svg", ".jpg", ".jpeg", ".md"):
            errors.append(f"markmap copy not allowed in repo: {f.relative_to(repo).as_posix()}")

    # ---- links in the maps section
    maps_body = bodies.get("maps", "")
    for name in MAP_PAGES:
        links = re.findall(r"\]\((\S*markmap/" + re.escape(name) + r")\)", maps_body)
        if not links:
            errors.append(f"maps section has no link to markmap/{name}")
            continue
        for url in links:
            if not url.startswith("https://"):
                errors.append(f"map link must be an absolute https Pages URL: {url}")
            elif a.pages_url and not url.startswith(a.pages_url.rstrip("/") + "/"):
                errors.append(f"map link {url} is not under --pages-url {a.pages_url}")

    for m in re.finditer(r"\[([^\]]+)\]\(\S*markmap/", maps_body):
        if PERSONA.search(m.group(1)):
            errors.append(f"map link text names a reader persona: {m.group(1)}. Name the map by the question it answers")
    if not (repo / "docs" / ".nojekyll").exists():
        warns.append("docs/.nojekyll missing. Add an empty file so Pages serves the HTML untouched")

    hit = local_path_in(generated, roots)
    if hit:
        errors.append(f"README contains a local path: {hit[:80]}")
    for s in a.forbid:
        if s and s.lower() in readme.lower():
            errors.append(f"README contains forbidden text: {s}")

    sys.stdout.reconfigure(encoding="utf-8")
    for e in errors:
        print("ERROR", e)
    for w in warns:
        print("WARN ", w)
    print(f"\nSummary: {len(errors)} error(s), {len(warns)} warning(s)")
    print("OK: repo is ready to push." if not errors else "FAIL: fix every ERROR before pushing.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
