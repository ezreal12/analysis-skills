#!/usr/bin/env python3
"""Convert an analysis document (analysis-md-writer format v2) into a markmap source.

Usage:
  python prepare_mindmap_md.py <analysis.md> <out-mindmap.md>

Mapping (text is kept verbatim, only re-laid out):
  "### File: `path` (N lines)"      -> "### File: <basename> (N lines)" + a detail with the full path
  "**Role:** ..."                    -> detail of the file node, one sentence per bullet
  "**Core — what you must know**"    -> "- Core — what you must know" wrapper
  "#### item (lines A–B)"            -> "  - item (lines A–B)" parent node
  each paragraph under a core item   -> "    - <label>" child + detail, one sentence per bullet
  "<details>" entries                -> "- Details (lower priority — expand)", one "  - label" node each
  other paragraphs                   -> "- <label>" node + detail
  code fences                        -> detail lines (fence kept)

Labels are generated from the first sentence, cut at 40 characters. Review them and shorten or
rewrite them by hand when they read badly. Details are never shortened.
"""
import argparse
import re
import sys

SENT_END = re.compile(r"(?<=[.!?。！？])\s+")
FILE_HEAD = re.compile(r"^### File: `([^`]+)`(.*)$")
CORE_HEAD = re.compile(r"^#### (.*)$")
DETAIL_BULLET = re.compile(r"^- \*\*(.+?)\*\*:?\s*(.*)$")
LIMIT = 40
LONG_LABEL = 60


def strip_md(text):
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    return text.strip()


def sentences(text):
    return [part.strip() for part in SENT_END.split(text) if part.strip()]


def auto_label(text, limit=LIMIT):
    plain = strip_md(text)
    if not plain:
        return ""
    first = sentences(plain)[0]
    if len(first) <= limit:
        return first
    cut = first[:limit]
    if " " in cut:
        cut = cut[: cut.rfind(" ")]
    return cut + "…"


def paragraphs(block_lines):
    blocks, current = [], []
    for line in block_lines:
        if line.strip() == "":
            if current:
                blocks.append(current)
                current = []
        else:
            current.append(line.strip())
    if current:
        blocks.append(current)
    return blocks


def split_front_matter(lines):
    """Return (front matter lines to keep, remaining lines)."""
    if not lines or lines[0].strip() != "---":
        return [], lines
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        return [], lines
    keep = []
    for line in lines[1:end]:
        if line.startswith(("title:", "description:")):
            keep.append(line)
    return keep, lines[end + 1 :]


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("source")
    parser.add_argument("output")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8")
    lines = open(args.source, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
    front, lines = split_front_matter(lines)

    out = []
    if front:
        out.append("---")
        out.extend(front)
        out.append("---")
        out.append("")

    def emit_code(label_indent, detail_indent, body):
        label = auto_label(" ".join(line for line in body if line.strip()) or "code")
        out.append(f"{label_indent}- {label}")
        out.append(f"{detail_indent}> ```")
        for line in body:
            out.append(f"{detail_indent}> {line}")
        out.append(f"{detail_indent}> ```")

    def emit_block(block, label_indent, detail_indent):
        if block and block[0].startswith("```"):
            body = [line for line in block if not line.startswith("```")]
            emit_code(label_indent, detail_indent, body)
            return
        text = " ".join(block)
        out.append(f"{label_indent}- {auto_label(text)}")
        for sentence in sentences(text):
            out.append(f"{detail_indent}> - {sentence}")

    index = 0
    in_file = False
    while index < len(lines):
        line = lines[index]

        if line.strip() == "---":
            index += 1
            continue

        if line.startswith("# "):
            out.append(line)
            in_file = False
            index += 1
            continue

        if line.startswith("## "):
            out.append(line)
            in_file = False
            index += 1
            continue

        match = FILE_HEAD.match(line)
        if match:
            path, rest = match.group(1), match.group(2)
            basename = re.split(r"[\\/]", path)[-1]
            out.append(f"### File: {basename}{rest}")
            out.append(f"> - **Path**: `{path}`")
            in_file = True
            index += 1
            continue

        if in_file and line.startswith("**Role:**"):
            text = line[len("**Role:**") :].strip()
            lookahead = index + 1
            while (
                lookahead < len(lines)
                and lines[lookahead].strip()
                and not lines[lookahead].startswith(("**", "<details>", "#", "---"))
            ):
                text += " " + lines[lookahead].strip()
                lookahead += 1
            for sentence in sentences(strip_md(text)):
                out.append(f"> - {sentence}")
            index = lookahead
            continue

        if in_file and line.strip() == "**Core — what you must know**":
            out.append("- Core — what you must know")
            index += 1
            continue

        if in_file and CORE_HEAD.match(line):
            title = CORE_HEAD.match(line).group(1).strip()
            out.append(f"  - {title}")
            index += 1
            lookahead = index
            block_lines = []
            while (
                lookahead < len(lines)
                and not lines[lookahead].startswith(("#", "<details>", "---"))
                and not FILE_HEAD.match(lines[lookahead])
            ):
                block_lines.append(lines[lookahead])
                lookahead += 1
            for block in paragraphs(block_lines):
                emit_block(block, "    ", "      ")
            index = lookahead
            continue

        if in_file and line.strip() == "<details>":
            out.append("- Details (lower priority — expand)")
            index += 1
            while index < len(lines) and lines[index].strip() != "</details>":
                entry = lines[index]
                if entry.startswith("- "):
                    match = DETAIL_BULLET.match(entry)
                    if match:
                        label, body = match.group(1).strip(), match.group(2)
                    else:
                        label, body = None, entry[2:]
                    lookahead = index + 1
                    while lookahead < len(lines) and lines[lookahead].startswith("  ") and lines[lookahead].strip():
                        body += " " + lines[lookahead].strip()
                        lookahead += 1
                    if label is None:
                        label = auto_label(body)
                    out.append(f"  - {label}")
                    for sentence in sentences(strip_md(body)):
                        out.append(f"    > - {sentence}")
                    index = lookahead
                    continue
                index += 1
            index += 1
            continue

        if not line.strip():
            index += 1
            continue

        block_lines = []
        lookahead = index
        while (
            lookahead < len(lines)
            and lines[lookahead].strip()
            and not lines[lookahead].startswith(("#", "<details>", "---"))
        ):
            block_lines.append(lines[lookahead])
            lookahead += 1
        if block_lines:
            if block_lines[0].startswith("```"):
                fence_end = [k for k, value in enumerate(block_lines) if k > 0 and value.startswith("```")]
                body = block_lines[1 : fence_end[0]] if fence_end else block_lines[1:]
                emit_code("", "  ", body)
            else:
                text = " ".join(block_lines)
                out.append(f"- {auto_label(text)}")
                for sentence in sentences(strip_md(text)):
                    out.append(f"  > - {sentence}")
            index = lookahead
        else:
            index += 1

    open(args.output, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    labels = [line.strip() for line in out if line.lstrip().startswith("- ") and len(line.strip()) > LONG_LABEL]
    print(f"wrote {args.output} ({len(out)} lines)")
    print(f"labels over {LONG_LABEL} chars: {len(labels)}")
    for label in labels[:20]:
        print("  ", label[:110])


if __name__ == "__main__":
    main()
