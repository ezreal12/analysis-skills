#!/usr/bin/env python3
"""Fail when a document says something the author said must not be published.

Usage:
  python check_forbidden.py <forbidden.txt> <file-or-dir> [<file-or-dir> ...]

forbidden.txt holds one rule per line: a regular expression, then ' # ' and the reason.
Lines starting with '#' are comments. Rules are case-insensitive. Write them from the
author's own words at the start of the run (the topics and sentences they do not want
published) and add a rule every time a reviewer finds a new way of saying the same thing.
Examples:
  AI|Claude|Copilot|agent|prompt # AI tool use is not disclosed
  failed attempt in (that period) # the failure story is excluded
  copyright # no copyright sentence in the introduction

A rule hits when it matches the visible text of a README or map source, or the decoded text
of a markmap page. Every hit is an ERROR with file, line and reason. Matches are only
candidates: a person decides whether the sentence really tells the forbidden story, but a
hit cannot be left unresolved. A date alone (for example "2026-09-22 to 09-29") is not the story, so write the
rule around the story words.
"""
import argparse
import html
import re
import sys
from pathlib import Path

EXT = {".md", ".html", ".htm", ".txt"}


def rules(path):
    out = []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        pat, _, why = ln.partition(" # ")
        try:
            rx = re.compile(pat.strip(), re.I)
        except re.error as e:
            sys.exit(f"bad rule (not a regular expression): {ln}\n  {e}")
        if rx.search(""):
            sys.exit(f"rule matches an empty string and would hit every line: {ln}\n"
                     "  Remove a stray '|' or write the words the author does not want published.")
        out.append((rx, why.strip() or pat.strip()))
    return out


def files(targets):
    for t in targets:
        p = Path(t)
        if p.is_file():
            yield p
        else:
            for f in sorted(p.rglob("*")):
                if f.is_file() and f.suffix.lower() in EXT and ".git" not in f.parts:
                    yield f


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rules")
    ap.add_argument("targets", nargs="+")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    rs = rules(a.rules)
    if not rs:
        sys.exit("no rules in " + a.rules)
    n = 0
    for f in files(a.targets):
        t = f.read_text(encoding="utf-8", errors="replace")
        if f.suffix.lower() in (".html", ".htm"):
            t = html.unescape(t.replace("\\n", "\n").replace('\\"', '"'))
            t = re.sub(r"<style.*?</style>|<script[^>]*src=[^>]*></script>", " ", t, flags=re.S)
            t = re.sub(r"<[^>]+>", " ", t)
        for i, ln in enumerate(t.splitlines(), 1):
            for rx, why in rs:
                m = rx.search(ln)
                if m:
                    n += 1
                    print(f"ERROR {f.name}:{i} '{m.group(0)[:40]}'  <- {why}")
    print(f"\nSummary: {n} hit(s)")
    print("OK: no forbidden topic found." if not n else "FAIL: rewrite or delete each hit, then rerun.")
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    main()
