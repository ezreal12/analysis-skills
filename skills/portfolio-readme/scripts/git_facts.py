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
    r"\b(fix|fixes|fixed|bug|bugfix|hotfix|revert|patch|crash|leak|race|deadlock|timeout|error|issue)\b"
    r"|수정|버그|오류|장애|해결|핫픽스",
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
    L.append(f"# 커밋 이력 사실: {repo.name}\n")
    L.append("git이 보여 주는 사실만 모았다. 해석해서 쓰기 전에 해당 커밋과 코드를 직접 연다.\n")
    L.append("## 기본\n")
    L.append("| 항목 | 값 |\n|---|---|")
    L.append(f"| HEAD | `{head}` ({branch}) |")
    L.append(f"| origin | {remote} |")
    L.append(f"| 기간 | {dates[0]} ~ {dates[-1]} |")
    L.append(f"| 커밋 수 (merge·bot 제외) | {len(commits)} |")
    L.append(f"| 추적 파일 수 | {len(tracked)} |")
    L.append(f"| 태그 수 | {len(tags)} |")
    L.append(f"| 작업일 수 (커밋이 있는 날짜) | {len({c['date'][:10] for c in commits})} |\n")

    # Branches that are ahead of the analysed one. The real work is not always on the default branch.
    refs = git(repo, "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin", "refs/heads", check=False).split()
    ahead = []
    for r in refs:
        if r.endswith("/HEAD") or r in (branch, "origin/" + branch, "origin"):
            continue
        n = git(repo, "rev-list", "--count", f"HEAD..{r}", check=False).strip()
        if n.isdigit() and int(n) > 0:
            ahead.append((r, int(n), git(repo, "log", "-1", "--format=%cs", r, check=False).strip()))
    L.append("## HEAD보다 앞선 브랜치\n")
    if ahead:
        L.append("**실제 작업이 이 브랜치들에 있을 수 있다. 분석할 브랜치를 사용자에게 확인한 뒤 진행한다.**\n")
        L.append("| 브랜치 | HEAD에 없는 커밋 | 마지막 커밋 |\n|---|---|---|")
        for r, n, d in sorted(ahead, key=lambda x: -x[1]):
            L.append(f"| `{r}` | {n} | {d} |")
        L.append("")
    else:
        L.append("없음. 분석 대상은 현재 브랜치뿐이다.\n")

    # Co-author trailers decide how the contribution may be described.
    trailer = git(repo, "log", "--format=%(trailers:key=Co-Authored-By,valueonly,separator=%x1f)", check=False)
    co = collections.Counter()
    n_trailer = 0
    for ln in trailer.splitlines():
        names = [re.sub(r"\s*<.*>\s*$", "", x).strip() for x in ln.split("\x1f") if x.strip()]
        if names:
            n_trailer += 1
            co.update(names)
    L.append("## 공동 작성자 줄 (Co-Authored-By)\n")
    if n_trailer:
        L.append(f"전체 {len(commits)}개 커밋 중 {n_trailer}개에 공동 작성자 줄이 있다. 기여를 \"혼자 작성\"으로 쓸 수 있는지는 "
                 "이 줄과 사용자 의사에 따라 정한다(SKILL.md의 정직성 규칙).\n")
        L.append("| 이름 | 커밋 |\n|---|---|")
        for nm, k in co.most_common(8):
            L.append(f"| {nm} | {k} |")
        L.append("")
    else:
        L.append("없음.\n")

    # authors
    by_author = collections.OrderedDict()
    for c in sorted(commits, key=lambda c: c["date"]):
        key = (c["author"], c["email"])
        e = by_author.setdefault(key, {"n": 0, "first": c["date"], "last": c["date"]})
        e["n"] += 1
        e["last"] = c["date"]
    L.append("## 작성자 (bot 제외)\n")
    L.append("| 작성자 | 커밋 | 첫 커밋 | 마지막 커밋 | --me 일치 |\n|---|---|---|---|---|")
    for (an, ae), e in sorted(by_author.items(), key=lambda kv: -kv[1]["n"]):
        mine = "예" if any(r.search(f"{an} <{ae}>") for r in me_res) else ""
        L.append(f"| {an} <{ae}> | {e['n']} | {e['first']} | {e['last']} | {mine} |")
    L.append("")

    # my contribution per top-level dir
    L.append("## 본인 기여 (커밋 기준)\n")
    if not me_res:
        L.append("--me를 주지 않았다. 위 표에서 본인 식별 패턴을 골라 다시 실행한다.\n")
    else:
        mine = [c for c in commits if is_me(c)]
        if not mine:
            L.append("--me 패턴과 일치하는 커밋이 없다. 패턴을 확인한다.\n")
        else:
            md = sorted(c["date"] for c in mine)
            L.append(f"- 본인 커밋: {len(mine)} / {len(commits)} ({len(mine) * 100 // len(commits)}%)")
            L.append(f"- 본인 커밋 기간: {md[0]} ~ {md[-1]}\n")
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
            L.append("| 영역 | 본인 커밋 / 영역 전체 커밋 | 비율 | 본인 변경 줄 수 (추가+삭제) |\n|---|---|---|---|")
            for d, n in sorted(all_dir.items(), key=lambda kv: -my_dir[kv[0]]):
                if my_dir[d] == 0:
                    continue
                L.append(f"| `{d}` | {my_dir[d]} / {n} | {my_dir[d] * 100 // n}% | {my_lines[d]} |")
            L.append("")

    # fix-like commits
    fixes = [c for c in commits if FIX.search(c["subject"])]
    L.append(f"## 수정 성격 커밋 (제목 기준, {len(fixes)}개 중 최근 40개)\n")
    L.append("트러블슈팅 후보다. 제목만으로 쓰지 말고 `git show <sha>`로 diff를 확인한다.\n")
    if fixes:
        L.append("| 날짜 | sha | 작성자 | 제목 | 바뀐 파일 수 |\n|---|---|---|---|---|")
        for c in sorted(fixes, key=lambda c: c["date"], reverse=True)[:40]:
            subj = c["subject"].replace("|", "\\|")
            L.append(f"| {c['date']} | `{c['sha'][:7]}` | {c['author']} | {subj} | {len(c['files'])} |")
    L.append("")

    fix_files = collections.Counter(p for c in fixes for p, _, _ in c["files"])
    L.append("## 수정 커밋이 몰린 파일 (상위 10)\n")
    for p, n in fix_files.most_common(10):
        L.append(f"- `{p}`: 수정 성격 커밋 {n}개")
    L.append("")

    churn = collections.Counter(p for c in commits for p, _, _ in c["files"])
    L.append("## 변경이 많은 파일 (커밋 수 상위 20)\n")
    for p, n in churn.most_common(20):
        L.append(f"- `{p}`: {n}개 커밋")
    L.append("")

    # TODO / FIXME
    todo = git(repo, "grep", "-n", "-I", "-w", "-E", "TODO|FIXME|HACK|XXX", check=False)
    todo_lines = [ln for ln in todo.splitlines() if ln.strip()]
    per_file = collections.Counter(ln.split(":", 1)[0] for ln in todo_lines)
    L.append(f"## TODO·FIXME·HACK·XXX ({len(todo_lines)}개)\n")
    for p, n in per_file.most_common(20):
        L.append(f"- `{p}`: {n}개")
    if todo_lines:
        L.append("\n<details><summary>전체 줄 (최대 80개)</summary>\n")
        for ln in todo_lines[:80]:
            L.append(f"- `{ln.strip()[:200]}`")
        L.append("\n</details>")
    L.append("")

    # stack / CI / tests
    names = {Path(p).name for p in tracked}
    L.append("## 스택·실행 단서 파일\n")
    found = [f for f in STACK_FILES if f in names]
    L.append("- " + (", ".join(f"`{f}`" for f in found) if found else "(없음)"))
    ci = [p for p in tracked if p.startswith(".github/workflows/") or p.startswith(".circleci/")]
    L.append("- CI: " + (", ".join(f"`{p}`" for p in ci) if ci else "(GitHub Actions·CircleCI 설정 없음)"))
    tests = [p for p in tracked if TEST_PATH.search(p)]
    test_dirs = collections.Counter(top_dir(p) for p in tests)
    L.append(f"- 테스트로 보이는 파일: {len(tests)}개"
             + (" — " + ", ".join(f"`{d}` {n}개" for d, n in test_dirs.most_common(8)) if tests else ""))
    L.append("")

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
