#!/usr/bin/env python3
"""Merge the structure-map guide with the per-file detail branch (public mode only).

Usage:
  python build_structure_map.py --guide maps/structure-guide.md \
      --detail maps/structure-detail.md --source-root <clone> \
      --repo-url https://github.com/<owner>/<repo> --ref <commit sha> \
      --out maps/structure.md

--detail is the output of analysis-md-markmap's prepare_mindmap_md.py, after the
labels were edited and verify_mindmap_counts.py printed OK. Its headings move one
level down so they sit under the guide section that holds the marker line
<!-- portfolio-readme:module-detail -->.

Absolute paths under --source-root become repo-relative, the root alone becomes
--repo-url, and every file node's "경로" detail becomes a link to that file at --ref.
No other text is changed.
Exit code 1 if the marker is missing, --source-root is not the clone's top folder, a
file path is not a tracked file of that clone, or a local path is left in the output.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import quote

MARKER = "<!-- portfolio-readme:module-detail -->"
PATH_DETAIL = re.compile(r"^(\s*)> - \*\*경로\*\*: `([^`]+)`\s*$")
HEADING = re.compile(r"^(#{1,5}) ")
HOME_PATH = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s]+|(?<![\w.])/(?:Users|home)/[^/\s]+", re.I)


def relative(path_text, root):
    p = Path(path_text)
    try:
        return PurePosixPath(p.resolve().relative_to(root)).as_posix()
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--guide", required=True)
    ap.add_argument("--detail", required=True)
    ap.add_argument("--source-root", required=True)
    ap.add_argument("--repo-url", required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    root = Path(a.source_root).resolve()
    top = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    if top.returncode != 0 or Path(top.stdout.strip()).resolve() != root:
        sys.exit(f"--source-root must be the top folder of the original clone: {root}")
    tracked = set(subprocess.run(["git", "-C", str(root), "-c", "core.quotepath=off", "ls-files"],
                                 capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.splitlines())
    base = a.repo_url.rstrip("/") + "/blob/" + a.ref + "/"
    guide = Path(a.guide).read_text(encoding="utf-8").split("\n")
    detail = Path(a.detail).read_text(encoding="utf-8").split("\n")

    marks = [i for i, ln in enumerate(guide) if ln.strip() == MARKER]
    if len(marks) != 1:
        sys.exit(f"guide must contain the marker line exactly once: {MARKER} (found {len(marks)})")

    # Any spelling of the source root inside running text: C:\a\b, C:/a/b, either case.
    root_variants = {str(root), root.as_posix()}
    root_re = re.compile(
        "(" + "|".join(re.escape(v) for v in sorted(root_variants, key=len, reverse=True)) + r")[\\/]([^\s`'\")\]|]+)",
        re.I,
    )
    bare_root_re = re.compile("|".join(re.escape(v) for v in sorted(root_variants, key=len, reverse=True)), re.I)

    out, linked, outside = [], 0, []
    seen_heading = False
    for ln in detail:
        if not seen_heading and ln.startswith(("title:", "description:")):
            continue  # front-matter lines kept by prepare_mindmap_md.py; the guide has its own
        if ln.startswith("# "):
            seen_heading = True
            continue  # document title; the guide section heading replaces it
        m = HEADING.match(ln)
        if m:
            seen_heading = True
            out.append("#" + ln)
            continue
        m = PATH_DETAIL.match(ln)
        if m:
            rel = relative(m.group(2), root)
            if rel is None or rel not in tracked:
                outside.append(m.group(2))
                out.append(ln)
                continue
            out.append(f"{m.group(1)}> - **경로**: [{rel}]({base}{quote(rel)})")
            linked += 1
            continue
        ln = root_re.sub(lambda mm: mm.group(2).replace("\\", "/"), ln)
        out.append(bare_root_re.sub(a.repo_url.rstrip("/"), ln))  # the root alone, e.g. "경로 접두사는 <root>"

    merged = guide[: marks[0]] + out + guide[marks[0] + 1:]
    Path(a.out).write_text("\n".join(merged), encoding="utf-8")

    def has_local(ln):
        low = ln.lower()
        return HOME_PATH.search(ln) or any(v.lower() in low for v in root_variants)

    left = [(i + 1, ln.strip()[:120]) for i, ln in enumerate(merged) if has_local(ln)]
    print(f"wrote {a.out}: {linked} file nodes linked to {base}")
    bad = False
    if outside:
        bad = True
        print(f"ERROR: {len(outside)} path(s) not tracked in --source-root (wrong analysis target?):")
        for p in outside[:20]:
            print("  ", p)
    if left:
        bad = True
        print(f"ERROR: {len(left)} line(s) still contain a local absolute path:")
        for n, t in left[:20]:
            print(f"   line {n}: {t}")
    if linked == 0:
        bad = True
        print("ERROR: no file node was linked. Is --detail the prepare_mindmap_md.py output?")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
