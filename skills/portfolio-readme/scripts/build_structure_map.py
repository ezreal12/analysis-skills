#!/usr/bin/env python3
"""Merge the structure-map guide with the per-file detail branch (public mode).

Usage:
  python build_structure_map.py --guide maps/structure-guide.md \
      --detail maps/structure-detail.md --source-root <clone> \
      --repo-url https://github.com/<owner>/<repo> --ref <commit sha> \
      --out maps/structure.md

--detail is the output of analysis-md-markmap's prepare_mindmap_md.py after the labels
were edited and verify_mindmap_counts.py printed OK. Its headings move one level down so
they sit under the guide section that holds the marker line
<!-- portfolio-readme:module-detail -->. The inserted branch is wrapped in
generated-start/generated-end markers; that region is exempt from node-shape rules but
not from public-text rules.

Absolute paths under --source-root become repository-relative, the root alone becomes
--repo-url, and every file node's Path detail becomes a link to that file at --ref.
No other text is changed.

Exit code 1 if the marker is missing, --source-root is not the clone's top folder, a
file path is not tracked in that clone, or a local path is left in the output.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import quote

MARKER = "<!-- portfolio-readme:module-detail -->"
GENERATED_START = "<!-- portfolio-readme:generated-start -->"
GENERATED_END = "<!-- portfolio-readme:generated-end -->"
PATH_DETAIL = re.compile(r"^(\s*)> - \*\*Path\*\*: `([^`]+)`\s*$")
HEADING = re.compile(r"^(#{1,5}) ")
HOME_PATH = re.compile(
    r"(?<![A-Za-z])[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s]+|(?<![\w.])/(?:Users|home)/[^/\s]+",
    re.I,
)
FRONT_KEYS = ("title:", "description:", "analysis_format:", "target_root:")


def relative(path_text, root):
    try:
        return PurePosixPath(Path(path_text).resolve().relative_to(root)).as_posix()
    except ValueError:
        return None


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--guide", required=True)
    parser.add_argument("--detail", required=True)
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--repo-url", required=True)
    parser.add_argument("--ref", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    root = Path(args.source_root).resolve()
    top = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if top.returncode != 0 or Path(top.stdout.strip()).resolve() != root:
        sys.exit(f"--source-root must be the top folder of the original clone: {root}")
    tracked = set(
        subprocess.run(
            ["git", "-C", str(root), "-c", "core.quotepath=off", "ls-files"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        ).stdout.splitlines()
    )
    base = args.repo_url.rstrip("/") + "/blob/" + args.ref + "/"
    guide = Path(args.guide).read_text(encoding="utf-8").split("\n")
    detail = Path(args.detail).read_text(encoding="utf-8").split("\n")

    marks = [index for index, line in enumerate(guide) if line.strip() == MARKER]
    if len(marks) != 1:
        sys.exit(f"guide must contain the marker line exactly once: {MARKER} (found {len(marks)})")

    root_variants = {str(root), root.as_posix()}
    root_re = re.compile(
        "(" + "|".join(re.escape(value) for value in sorted(root_variants, key=len, reverse=True))
        + r")[\\/]([^\s`'\")\]|]+)",
        re.I,
    )
    bare_root_re = re.compile(
        "|".join(re.escape(value) for value in sorted(root_variants, key=len, reverse=True)), re.I
    )

    out, linked, outside = [], 0, []
    seen_heading = False
    for line in detail:
        if not seen_heading and (line.startswith(FRONT_KEYS) or line.strip() == "---"):
            continue
        if line.startswith("# "):
            seen_heading = True
            continue
        match = HEADING.match(line)
        if match:
            seen_heading = True
            out.append("#" + line)
            continue
        match = PATH_DETAIL.match(line)
        if match:
            rel = relative(match.group(2), root)
            if rel is None or rel not in tracked:
                outside.append(match.group(2))
                out.append(line)
                continue
            out.append(f"{match.group(1)}> - **Path**: [{rel}]({base}{quote(rel)})")
            linked += 1
            continue
        line = root_re.sub(lambda m: m.group(2).replace("\\", "/"), line)
        out.append(bare_root_re.sub(args.repo_url.rstrip("/"), line))

    merged = (
        guide[: marks[0]]
        + [GENERATED_START]
        + out
        + [GENERATED_END]
        + guide[marks[0] + 1 :]
    )
    Path(args.out).write_text("\n".join(merged), encoding="utf-8", newline="\n")

    def has_local(line):
        low = line.lower()
        return bool(HOME_PATH.search(line)) or any(value.lower() in low for value in root_variants)

    left = [(index + 1, line.strip()[:120]) for index, line in enumerate(merged) if has_local(line)]
    print(f"wrote {args.out}: {linked} file nodes linked to {base}")
    bad = False
    if outside:
        bad = True
        print(f"ERROR: {len(outside)} path(s) not tracked in --source-root (wrong analysis target?):")
        for path in outside[:20]:
            print("  ", path)
    if left:
        bad = True
        print(f"ERROR: {len(left)} line(s) still contain a local absolute path:")
        for number, text in left[:20]:
            print(f"   line {number}: {text}")
    if linked == 0:
        bad = True
        print("ERROR: no file node was linked. Is --detail the prepare_mindmap_md.py output?")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
