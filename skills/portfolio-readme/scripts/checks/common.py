"""Shared helpers for the portfolio checks."""

import html
import os
import re
from pathlib import Path

FENCE = re.compile(r"^\s*```.*?^\s*```", re.M | re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)
FRONT = re.compile(r"\A---\n.*?\n---\n", re.S)
INLINE = re.compile(r"`[^`\n]+`")
HOME_PATH = re.compile(
    r"(?<![A-Za-z])[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s]+|(?<![\w.])/(?:Users|home)/[^/\s]+",
    re.I,
)
SOURCE_EXT = {".md", ".html", ".htm", ".txt"}
CODE_EXT = {
    ".py", ".pyc", ".js", ".ts", ".java", ".kt", ".c", ".h", ".cpp", ".hpp", ".cs", ".go",
    ".rs", ".rb", ".php", ".swift", ".m", ".mm", ".sh", ".ps1", ".bat", ".sql", ".json",
    ".yml", ".yaml", ".toml", ".ini", ".cfg", ".xml", ".gradle", ".properties",
}
GENERATED_START = "portfolio-readme:generated-start"
GENERATED_END = "portfolio-readme:generated-end"


def read_text(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def is_html(path):
    return Path(path).suffix.lower() in (".html", ".htm")


def html_to_text(text):
    text = html.unescape(text.replace("\\n", "\n").replace('\\"', '"'))
    text = re.sub(r"<style.*?</style>|<script[^>]*src=[^>]*></script>", " ", text, flags=re.S)
    return re.sub(r"<[^>]+>", " ", text)


def text_of(path):
    raw = read_text(path)
    return html_to_text(raw) if is_html(path) else raw


def iter_files(targets, exts=None):
    exts = exts or SOURCE_EXT
    for target in targets:
        path = Path(target)
        if path.is_file():
            yield path
            continue
        if not path.exists():
            continue
        for candidate in sorted(path.rglob("*")):
            if candidate.is_file() and candidate.suffix.lower() in exts and ".git" not in candidate.parts:
                yield candidate


def generated_line_numbers(raw):
    """Line indices (0-based) inside generated-start/end regions."""
    numbers = set()
    active = False
    for index, line in enumerate(raw.split("\n")):
        if GENERATED_START in line:
            active = True
            continue
        if GENERATED_END in line:
            active = False
            continue
        if active:
            numbers.add(index)
    return numbers
