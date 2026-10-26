#!/usr/bin/env python3
"""Collect commit-history facts that a portfolio README can cite without an interview.

Usage:
  python git_facts.py <repo_dir> [--me PATTERN ...] [--out facts.md] [--depth 2]

--me is a case-insensitive regex matched against "name <email>" of each commit
author. Repeat it for several identities (a personal and a company e-mail, say).
Without --me the author table is still printed, so the identity can be picked
from it and the script run again.

Everything in the output comes from git. What a fix commit was about, or why a
technology was chosen, is left to the reader: open the commit before citing it.
"""
import argparse
import collections
import re
import subprocess
import sys
from pathlib import Path

BOT = re.compile(r"\[bot\]|dependabot|renovate|github-actions|greenkeeper|snyk-bot", re.I)
FIX = re.compile(
    r"\b(fix|fixes|fixed|bug|bugfix|hotfix|revert|patch|crash|leak|race|deadlock|timeout|error|issue)\b",
    re.I,
)
STACK_FILES = [
    "package.json", "pnpm-lock.yaml", "yarn.lock", "requirements.txt", "pyproject.toml",
    "setup.py", "Pipfile", "poetry.lock", "pom.xml", "build.gradle", "build.gradle.kts",
    "go.mod", "Cargo.toml", "Gemfile", "composer.json", "pubspec.yaml", "Package.swift",
    "CMakeLists.txt", "Makefile", "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
    "compose.yml", "compose.yaml", ".gitlab-ci.yml", "Jenkinsfile", "vercel.json",
    "netlify.toml", "serverless.yml", "app.yaml", "Procfile",
]
TEST_PATH = re.compile(
    r"(^|/)(tests?|__tests__|spec|specs|e2e|integration-tests?)/"
    r"|(^|/)test_[^/]+\.py$|_test\.(py|go)$|\.(test|spec)\.[jt]sx?$|Tests?\.(java|kt|cs|swift)$",
    re.I,
)


def git(repo, *args, check=True):
    cmd = ["git", "-C", str(repo), "-c", "core.quotepath=off", *args]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def resolve_rename(path):
    m = re.search(r"\{([^{}]*) => ([^{}]*)\}", path)
    if m:
        path = path[: m.start()] + m.group(2) + path[m.end():]
        return re.sub(r"/{2,}", "/", path)
    if " => " in path:
        return path.split(" => ", 1)[1]
    return path


DEPTH = 2


def top_dir(path):
    """Directory of a path cut to DEPTH levels: src/api/v1/x.py -> src/api/ (DEPTH 2)."""
    dirs = path.split("/")[:-1]
    return "/".join(dirs[:DEPTH]) + "/" if dirs else "(root)"


def load_commits(repo):
    """One entry per non-merge commit: sha, author, email, date, subject, files[(path, add, del)]."""
    out = git(repo, "log", "--no-merges", "--date=short", "--numstat",
              "--format=@@%H%x1f%an%x1f%ae%x1f%ad%x1f%s")
    commits = []
    for line in out.splitlines():
        if line.startswith("@@"):
            sha, an, ae, ad, subj = line[2:].split("\x1f", 4)
            commits.append({"sha": sha, "author": an, "email": ae, "date": ad,
                            "subject": subj, "files": []})
        elif line.strip() and commits:
            parts = line.split("\t", 2)
            if len(parts) == 3:
                add = int(parts[0]) if parts[0].isdigit() else 0
                dele = int(parts[1]) if parts[1].isdigit() else 0
                commits[-1]["files"].append((resolve_rename(parts[2]), add, dele))
    return commits


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("--me", action="append", default=[])
    ap.add_argument("--out")
    ap.add_argument("--depth", type=int, default=2, help="directory levels used to group contribution (default 2)")
    a = ap.parse_args()
    global DEPTH
    DEPTH = max(1, a.depth)

    repo = Path(a.repo).resolve()
    if not (repo / ".git").exists() and git(repo, "rev-parse", "--is-inside-work-tree", check=False).strip() != "true":
        sys.exit(f"not a git repository: {repo}")
    if git(repo, "rev-parse", "--is-shallow-repository").strip() == "true":
        print("WARNING: shallow clone. Counts below cover only the fetched history.", file=sys.stderr)

    me_res = [re.compile(p, re.I) for p in a.me]
    commits = [c for c in load_commits(repo) if not BOT.search(f"{c['author']} {c['email']}")]
    if not commits:
        sys.exit("no commits found (empty repository, or every commit is from a bot)")

    def is_me(c):
        ident = f"{c['author']} <{c['email']}>"
        return any(r.search(ident) for r in me_res)

    head = git(repo, "rev-parse", "HEAD").strip()
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    remote = git(repo, "remote", "get-url", "origin", check=False).strip() or "(none)"
    dates = sorted(c["date"] for c in commits)
    tags = [t for t in git(repo, "tag").splitlines() if t.strip()]
    tracked = [p for p in git(repo, "ls-files").splitlines() if p.strip()]

    L = []
    L.append(f"# Commit history facts: {repo.name}\n")
    L.append("Only facts git shows. Open the commit and the code before interpreting anything.\n")
    L.append("## Basics\n")
    L.append("| Item | Value |\n|---|---|")
    L.append(f"| HEAD | `{head}` ({branch}) |")
    L.append(f"| origin | {remote} |")
    L.append(f"| Period | {dates[0]} to {dates[-1]} |")
    L.append(f"| Commits (merge and bot excluded) | {len(commits)} |")
    L.append(f"| Tracked files | {len(tracked)} |")
    L.append(f"| Tags | {len(tags)} |")
    L.append(f"| Active days (dates with commits) | {len({c['date'][:10] for c in commits})} |\n")

    # Branches that are ahead of the analysed one. The real work is not always on the default branch.
    refs = git(repo, "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin", "refs/heads", check=False).split()
    ahead = []
    for r in refs:
        if r.endswith("/HEAD") or r in (branch, "origin/" + branch, "origin"):
            continue
        n = git(repo, "rev-list", "--count", f"HEAD..{r}", check=False).strip()
        if n.isdigit() and int(n) > 0:
            ahead.append((r, int(n), git(repo, "log", "-1", "--format=%cs", r, check=False).strip()))
    L.append("## Branches ahead of HEAD\n")
    if ahead:
        L.append("**The real work may be on these branches. Confirm the analysis branch with the user before proceeding.**\n")
        L.append("| Branch | Commits not in HEAD | Last commit |\n|---|---|---|")
        for r, n, d in sorted(ahead, key=lambda x: -x[1]):
            L.append(f"| `{r}` | {n} | {d} |")
        L.append("")
    else:
        L.append("None. The analysed branch is the only one.\n")

    # Co-author trailers decide how the contribution may be described.
    trailer = git(repo, "log", "--format=%(trailers:key=Co-Authored-By,valueonly,separator=%x1f)", check=False)
    co = collections.Counter()
    n_trailer = 0
    for ln in trailer.splitlines():
        names = [re.sub(r"\s*<.*>\s*$", "", x).strip() for x in ln.split("\x1f") if x.strip()]
        if names:
            n_trailer += 1
            co.update(names)
    L.append("## Co-author trailers (Co-Authored-By)\n")
    if n_trailer:
        L.append(f"{n_trailer} of {len(commits)} commits have a co-author trailer. Whether the contribution may be described as sole authorship depends on these trailers and the user's decision (SKILL.md honesty rules).\n")
        L.append("| Name | Commits |\n|---|---|")
        for nm, k in co.most_common(8):
            L.append(f"| {nm} | {k} |")
        L.append("")
    else:
        L.append("None.\n")

    # authors
    by_author = collections.OrderedDict()
    for c in sorted(commits, key=lambda c: c["date"]):
        key = (c["author"], c["email"])
        e = by_author.setdefault(key, {"n": 0, "first": c["date"], "last": c["date"]})
        e["n"] += 1
        e["last"] = c["date"]
    L.append("## Authors (bots excluded)\n")
    L.append("| Author | Commits | First commit | Last commit | --me match |\n|---|---|---|---|---|")
    for (an, ae), e in sorted(by_author.items(), key=lambda kv: -kv[1]["n"]):
        mine = "yes" if any(r.search(f"{an} <{ae}>") for r in me_res) else ""
        L.append(f"| {an} <{ae}> | {e['n']} | {e['first']} | {e['last']} | {mine} |")

    # my contribution per top-level dir
    # my contribution per top-level dir
    L.append("## Your contribution (commit basis)\n")
    if not me_res:
        L.append("No --me pattern was given. Pick your identity from the table above and run again.\n")
    else:
        mine = [c for c in commits if is_me(c)]
        if not mine:
            L.append("No commit matches the --me pattern. Check the pattern.\n")
        else:
            md = sorted(c["date"] for c in mine)
            L.append(f"- Your commits: {len(mine)} / {len(commits)} ({len(mine) * 100 // len(commits)}%)")
            L.append(f"- Your commit period: {md[0]} to {md[-1]}\n")
            all_dir = collections.Counter()
            my_dir = collections.Counter()
            my_lines = collections.Counter()
            for c in commits:
                dirs = {top_dir(p) for p, _, _ in c["files"]}
                for d in dirs:
                    all_dir[d] += 1
                    if is_me(c):
                        my_dir[d] += 1
                if is_me(c):
                    for p, ad, de in c["files"]:
                        my_lines[top_dir(p)] += ad + de
            L.append("| Area | Your commits / area commits | Share | Your changed lines (added and deleted) |\n|---|---|---|---|")
            for d, n in sorted(all_dir.items(), key=lambda kv: -my_dir[kv[0]]):
                if my_dir[d] == 0:
                    continue
                L.append(f"| `{d}` | {my_dir[d]} / {n} | {my_dir[d] * 100 // n}% | {my_lines[d]} |")
            L.append("")

    # fix-like commits
    fixes = [c for c in commits if FIX.search(c["subject"])]
    L.append(f"## Fix-like commits (by subject, latest 40 of {len(fixes)})\n")
    L.append("Troubleshooting candidates. Do not write from the subject alone; inspect the diff with `git show <sha>`.\n")
    if fixes:
        L.append("| Date | sha | Author | Subject | Files changed |\n|---|---|---|---|---|")
        for c in sorted(fixes, key=lambda c: c["date"], reverse=True)[:40]:
            subj = c["subject"].replace("|", "\\|")
            L.append(f"| {c['date']} | `{c['sha'][:7]}` | {c['author']} | {subj} | {len(c['files'])} |")
    L.append("")

    fix_files = collections.Counter(p for c in fixes for p, _, _ in c["files"])
    L.append("## Files with the most fix commits (top 10)\n")
    for p, n in fix_files.most_common(10):
        L.append(f"- `{p}`: {n} fix-like commits")
    L.append("")

    churn = collections.Counter(p for c in commits for p, _, _ in c["files"])
    L.append("## Most changed files (top 20 by commit count)\n")
    for p, n in churn.most_common(20):
        L.append(f"- `{p}`: {n} commits")
    L.append("")

    # TODO / FIXME
    todo = git(repo, "grep", "-n", "-I", "-w", "-E", "TODO|FIXME|HACK|XXX", check=False)
    todo_lines = [ln for ln in todo.splitlines() if ln.strip()]
    per_file = collections.Counter(ln.split(":", 1)[0] for ln in todo_lines)
    L.append(f"## TODO / FIXME / HACK / XXX ({len(todo_lines)})\n")
    for p, n in per_file.most_common(20):
        L.append(f"- `{p}`: {n}")
    if todo_lines:
        L.append("\n<details><summary>All lines (up to 80)</summary>\n")
        for ln in todo_lines[:80]:
            L.append(f"- `{ln.strip()[:200]}`")
        L.append("\n</details>")
    L.append("")

    # stack / CI / tests
    names = {Path(p).name for p in tracked}
    L.append("## Stack and run clues\n")
    found = [f for f in STACK_FILES if f in names]
    L.append("- " + (", ".join(f"`{f}`" for f in found) if found else "(none)"))
    ci = [p for p in tracked if p.startswith(".github/workflows/") or p.startswith(".circleci/")]
    L.append("- CI: " + (", ".join(f"`{p}`" for p in ci) if ci else "(no GitHub Actions or CircleCI configuration)"))
    tests = [p for p in tracked if TEST_PATH.search(p)]
    test_dirs = collections.Counter(top_dir(p) for p in tests)
    L.append(f"- Test-like files: {len(tests)}"
             + (" — " + ", ".join(f"`{d}`: {n}" for d, n in test_dirs.most_common(8)) if tests else ""))

    text = "\n".join(L) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"wrote {a.out}")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)
    print(f"commits={len(commits)} authors={len(by_author)} fix_like={len(fixes)} todo={len(todo_lines)} tests={len(tests)}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
