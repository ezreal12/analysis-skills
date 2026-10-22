#!/usr/bin/env python3
"""Convert an analysis Markdown document (analysis-md-writer format) into a markmap-dev source.

Usage:
  python prepare_mindmap_md.py <analysis.md> <out-mindmap.md>

Mapping (text is kept verbatim, only re-laid out):
  "### 파일: `path` (N줄)"        -> "### 파일: <basename> (N줄)" + detail with full path
  "**역할:** ..."                  -> detail of the file node (one sentence per bullet)
  "**핵심 — ...**"                 -> "- 핵심 — ..." wrapper
  "#### 항목 (줄)"                 -> "  - 항목 (줄)" parent node
  each paragraph under a core item -> "    - <label>" child + detail (one sentence per bullet)
  "<details>" bullets              -> "- 세부 내용 (중요도 낮음)" wrapper, one "  - label" node per bullet
  other paragraphs (e.g. closing)  -> "- <label>" node + detail
  code fences                      -> detail lines (fence removed)

Labels are auto-generated from the first sentence, cut to 40 characters. Review them and
shorten or rewrite them by hand if they read badly. The detail is never shortened.
"""
import re
import sys

SENT_END = re.compile(r"(?<=[다요음임됨까])\.(?=\s)")
FILE_HEAD = re.compile(r"^### 파일: `([^`]+)`(.*)$")
CORE_HEAD = re.compile(r"^#### (.*)$")
BOLD_WRAP = re.compile(r"^\*\*(.+?)\*\*\s*$")
DETAIL_BULLET = re.compile(r"^- \*\*(.+?)\*\*:?\s*(.*)$")


def strip_md(text):
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    return text.strip()


def sentences(text):
    parts = SENT_END.split(text)
    out = []
    for i, p in enumerate(parts):
        out.append(p if i == len(parts) - 1 else p + ".")
    return [s.strip() for s in out if s.strip()]


def auto_label(text, limit=40):
    first = sentences(strip_md(text))[0] if strip_md(text) else ""
    if len(first) <= limit:
        return first
    cut = first[:limit]
    if " " in cut:
        cut = cut[: cut.rfind(" ")]
    return cut + "…"


def paragraphs(block_lines):
    blocks, cur = [], []
    for ln in block_lines:
        if ln.strip() == "":
            if cur:
                blocks.append(cur)
                cur = []
        else:
            cur.append(ln.strip())
    if cur:
        blocks.append(cur)
    return blocks


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    lines = open(sys.argv[1], encoding="utf-8").read().split("\n")
    out = []
    i = 0
    in_file = False
    in_core = False

    def emit_code(indent_label, indent_detail, body):
        label = auto_label(" ".join(b for b in body if b.strip()) or "코드")
        out.append(f"{indent_label}- {label}")
        out.append(f"{indent_detail}> ```")
        for b in body:
            out.append(f"{indent_detail}> {b}")
        out.append(f"{indent_detail}> ```")

    def emit_block(block, indent_label, indent_detail):
        if block and block[0].startswith("```"):
            body = [b for b in block if not b.startswith("```")]
            emit_code(indent_label, indent_detail, body)
            return
        text = " ".join(block)
        out.append(f"{indent_label}- {auto_label(text)}")
        for s in sentences(text):
            out.append(f"{indent_detail}> - {s}")

    while i < len(lines):
        line = lines[i]

        if line.strip() == "---":
            i += 1
            continue

        if line.startswith("title:") or line.startswith("description:"):
            out.append(line)
            i += 1
            continue

        if line.startswith("# "):
            out.append(line)
            in_file = in_core = False
            i += 1
            continue

        if line.startswith("## "):
            out.append(line)
            in_file = in_core = False
            i += 1
            continue

        m = FILE_HEAD.match(line)
        if m:
            path, rest = m.group(1), m.group(2)
            base = re.split(r"[\\/]", path)[-1]
            out.append(f"### 파일: {base}{rest}")
            out.append(f"> - **경로**: `{path}`")
            in_file, in_core = True, False
            i += 1
            continue

        if in_file and line.startswith("**역할:**"):
            text = line[len("**역할:**"):].strip()
            j = i + 1
            while j < len(lines) and lines[j].strip() and not lines[j].startswith(("**", "<details>", "#", "---")):
                text += " " + lines[j].strip()
                j += 1
            for s in sentences(strip_md(text)):
                out.append(f"> - {s}")
            i = j
            continue

        if in_file and BOLD_WRAP.match(line) and "핵심" in line:
            out.append("- 핵심 — 꼭 알아야 할 내용")
            in_core = True
            i += 1
            continue

        if in_file and CORE_HEAD.match(line):
            title = CORE_HEAD.match(line).group(1).strip()
            out.append(f"  - {title}")
            in_core = True
            i += 1
            j = i
            block_lines = []
            while j < len(lines) and not lines[j].startswith(("#", "<details>", "---")) and not FILE_HEAD.match(lines[j]):
                block_lines.append(lines[j])
                j += 1
            for block in paragraphs(block_lines):
                emit_block(block, "    ", "      ")
            i = j
            continue

        if in_file and line.strip() == "<details>":
            out.append("- 세부 내용 (중요도 낮음)")
            i += 1
            while i < len(lines) and lines[i].strip() != "</details>":
                b = lines[i]
                if b.startswith("- "):
                    dm = DETAIL_BULLET.match(b)
                    if dm:
                        label, body = dm.group(1).strip(), dm.group(2)
                    else:
                        label, body = None, b[2:]
                    j = i + 1
                    while j < len(lines) and lines[j].startswith("  ") and lines[j].strip():
                        body += " " + lines[j].strip()
                        j += 1
                    if label is None:
                        label = auto_label(body)
                    out.append(f"  - {label}")
                    for s in sentences(strip_md(body)):
                        out.append(f"    > - {s}")
                    i = j
                    continue
                i += 1
            i += 1
            in_core = False
            continue

        if not line.strip():
            i += 1
            continue

        block_lines = []
        j = i
        while j < len(lines) and lines[j].strip() and not lines[j].startswith(("#", "<details>", "---")):
            block_lines.append(lines[j])
            j += 1
        if block_lines:
            if block_lines[0].startswith("```"):
                fence_end = [k for k, b in enumerate(block_lines) if k > 0 and b.startswith("```")]
                body = block_lines[1 : fence_end[0]] if fence_end else block_lines[1:]
                emit_code("", "  ", body)
            else:
                text = " ".join(block_lines)
                out.append(f"- {auto_label(text)}")
                for s in sentences(strip_md(text)):
                    out.append(f"  > - {s}")
            i = j
        else:
            i += 1

    open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out))
    labels = [l.strip() for l in out if l.lstrip().startswith("- ") and len(l.strip()) > 64]
    print(f"wrote {sys.argv[2]} ({len(out)} lines)")
    print(f"labels over 60 chars: {len(labels)}")
    for l in labels[:20]:
        print("  ", l[:110])


if __name__ == "__main__":
    main()
