#!/usr/bin/env python3
"""Tree operations for portfolio markmap sources (the structure map and the process map).

Usage:
  python markmap_tree.py stats    <map.md>
  python markmap_tree.py unwrap   <in.md> <out.md>
  python markmap_tree.py flatten  <in.md> <out.md>
  python markmap_tree.py assemble <base.md> <piece.md> [<piece.md> ...] <out.md>

Input model (writing-guide section J):
  - The lines before the first "## " are the header (front matter and H1). They are kept as they are.
  - "## " starts a section. A section is depth 1 when depth is counted.
  - "- " is a node. Two spaces of indent make one level; a child is indented two more spaces than its parent.
  - "> " lines are the detail of the node above them. A bare ">" line is a blank line inside the detail.
  - An H1 in the body, a plain text line outside a detail, a tab in indentation, an odd indent,
    or a skipped level is an error that names the file and the line.

Commands:
  stats     Print one JSON object: nodes (bullets only), one_child_nodes, leaves,
            nodes_without_detail (leaves and internal nodes), nodes_detail_under_2_items
            (concrete items: top-level list items and table data rows),
            detail_one_child_links (1:1 chains inside details), max_depth.
            A section (H2) is depth 1, so a top-level node is depth 2. Depth is a result, not a target.
  unwrap    A node with exactly one child moves the child into its own detail: the label goes on a
            "- **label**" line and the child's detail is indented under it. The child's children become
            this node's children. The pass is post-order and repeats while a node has one child.
            Labels longer than 40 characters are written without bold, as the first version did.
            Sections (H2) are handled the same way.
  flatten   Inside each detail, an item with exactly one child item is merged into "- **A**: B".
            The merge repeats down a chain. An item with two or more children is kept as it is.
  assemble  base.md gives the header (front matter and H1) and the order and titles of the H2 sections.
            The H2 sections of all piece files are collected in argument order and their count must equal
            base's count, otherwise it is an error. For each base position the piece with the same position
            and title is used; failing that, a piece with the same title; failing that, the piece at the
            same position. The output heading is base's title. A piece's own header is ignored.
"""
import argparse
import json
import re
import sys

MIN_DETAIL_ITEMS = 2
LONG_LABEL = 40

BUL = re.compile(r"^( *)- (.*)$")
QUO = re.compile(r"^( *)>(.*)$")
ITEM = re.compile(r"^(\s*)([-*]|\d+[.)])\s+(\S.*)$")
TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{2,}[\s:|-]*$")


class MapError(Exception):
    pass


class Node:
    def __init__(self, kind, text, indent, line):
        self.kind = kind          # "h2" or "bul"
        self.text = text
        self.indent = indent      # spaces; a section uses -2 so that its top-level nodes sit at indent 0
        self.line = line
        self.children = []
        self.detail = []          # lines after "> " removed; "" is a blank line inside the detail


class Item:
    """A list item inside a detail (flatten and the 1:1 count work on these)."""
    def __init__(self, marker, text, indent):
        self.marker = marker
        self.text = text
        self.indent = indent
        self.children = []


def parse(text, name="input"):
    """Return (header_lines, sections). Sections are Node objects of kind 'h2'."""
    header, sections = [], []
    in_body = False
    sec = None
    stack = []
    pending_blank = False
    for no, ln in enumerate(text.split("\n"), 1):
        if not in_body:
            if ln.startswith("## "):
                in_body = True
            else:
                header.append(ln)
                continue
        if re.match(r"^[ \t]*\t", ln):
            raise MapError(f"{name}:{no}: tab indentation is not allowed. Use two spaces per level")
        if ln.startswith("## "):
            sec = Node("h2", ln[3:].strip(), -2, no)
            sections.append(sec)
            stack = [sec]
            pending_blank = False
            continue
        if ln.startswith("# "):
            raise MapError(f"{name}:{no}: H1 may appear only in the header (before the first ## section)")
        if ln.strip() == "":
            pending_blank = True
            continue
        m = BUL.match(ln)
        if m:
            ind = len(m.group(1))
            if ind % 2:
                raise MapError(f"{name}:{no}: indent of {ind} spaces is odd. Use two spaces per level")
            while len(stack) > 1 and stack[-1].indent >= ind:
                stack.pop()
            parent = stack[-1]
            if ind != parent.indent + 2:
                raise MapError(f"{name}:{no}: indent {ind} skips a level under '{parent.text[:30]}'")
            node = Node("bul", m.group(2), ind, no)
            parent.children.append(node)
            stack.append(node)
            pending_blank = False
            continue
        q = QUO.match(ln)
        if q:
            qind = len(q.group(1))
            owner = stack[-1]
            if owner.indent >= qind:
                raise MapError(f"{name}:{no}: a '>' detail must be indented deeper than the node above it")
            body = q.group(2)
            if body.startswith(" "):
                body = body[1:]
            if body.strip() == "":
                pending_blank = True
                continue
            if pending_blank and owner.detail:
                owner.detail.append("")
            pending_blank = False
            owner.detail.append(body)
            continue
        raise MapError(f"{name}:{no}: plain text outside a '>' detail: {ln.strip()[:40]}")
    return header, sections


def _walk(nodes, depth=0):
    """Yield (bullet, structural depth). Depth 0 is a top-level node under a section."""
    for n in nodes:
        yield n, depth
        yield from _walk(n.children, depth + 1)


def _detail_forest(lines):
    """Items with their children; plain lines (tables, text, blanks) are kept as strings and reset nesting."""
    roots, stack = [], []
    for ln in lines:
        m = ITEM.match(ln)
        if not m:
            roots.append(ln)
            stack = []
            continue
        it = Item(m.group(2), m.group(3), len(m.group(1)))
        while stack and stack[-1].indent >= it.indent:
            stack.pop()
        (stack[-1].children if stack else roots).append(it)
        stack.append(it)
    return roots


def _items(roots):
    for r in roots:
        if isinstance(r, Item):
            yield r
            yield from _items(r.children)


def concrete_items(lines):
    """Concrete items of one detail: top-level list items plus table data rows (header and separator excluded)."""
    items = [len(m.group(1)) for m in (ITEM.match(ln) for ln in lines) if m]
    base = min(items, default=0)
    top = sum(1 for ind in items if ind == base)
    rows = [ln for ln in lines if ln.strip().startswith("|") and not TABLE_SEP.match(ln)]
    return top + max(len(rows) - 1, 0)


def single_links(lines):
    """Items inside one detail that have exactly one child item (1:1 chains)."""
    return sum(1 for it in _items(_detail_forest(lines)) if len(it.children) == 1)


def _all_nodes(sections):
    """Sections and bullets, each with its detail."""
    for s in sections:
        yield s
    for n, _ in _walk(_bullets(sections)):
        yield n


def _bullets(sections):
    for s in sections:
        yield from s.children


def stats(sections):
    nodes = one = leaves = no_detail = thin = links = 0
    max_depth = 1 if sections else 0
    for n, d in _walk(list(_bullets(sections))):
        nodes += 1
        max_depth = max(max_depth, d + 2)
        if len(n.children) == 1:
            one += 1
        if not n.children:
            leaves += 1
        if not n.detail:
            no_detail += 1
        elif concrete_items(n.detail) < MIN_DETAIL_ITEMS:
            thin += 1
    for node in _all_nodes(sections):
        if node.detail:
            links += single_links(node.detail)
    return {
        "nodes": nodes,
        "one_child_nodes": one,
        "leaves": leaves,
        "nodes_without_detail": no_detail,
        "nodes_detail_under_2_items": thin,
        "detail_one_child_links": links,
        "max_depth": max_depth,
    }


def _unwrap(node):
    for c in node.children:
        _unwrap(c)
    while len(node.children) == 1:
        c = node.children[0]
        label = f"**{c.text}**" if len(c.text) <= LONG_LABEL else c.text
        node.detail.append(f"- {label}")
        node.detail.extend(("  " + q) if q else "" for q in c.detail)
        node.children = c.children


def unwrap(sections):
    for s in sections:
        _unwrap(s)


def _merge(item):
    while len(item.children) == 1:
        c = item.children[0]
        if not item.text.startswith("**"):
            item.text = f"**{item.text}**"
        item.text = f"{item.text}: {c.text}"
        item.children = c.children
    for ch in item.children:
        _merge(ch)


def _emit(nodes, out, depth=0):
    for x in nodes:
        if isinstance(x, Item):
            out.append("  " * depth + x.marker + " " + x.text)
            _emit(x.children, out, depth + 1)
        else:
            out.append(x)


def _flatten_lines(lines):
    roots = _detail_forest(lines)
    for r in roots:
        if isinstance(r, Item):
            _merge(r)
    out = []
    _emit(roots, out)
    return out


def flatten(sections):
    for node in _all_nodes(sections):
        if node.detail:
            node.detail = _flatten_lines(node.detail)


def render(node, out, depth=0):
    if node.kind == "h2":
        out.append("## " + node.text)
        qind = ""
    else:
        out.append("  " * depth + "- " + node.text)
        qind = "  " * (depth + 1)
    for q in node.detail:
        out.append(qind + "> " + q if q else qind + ">")
    for c in node.children:
        render(c, out, depth + 1 if node.kind == "bul" else 0)


def document(header, sections):
    out = list(header)
    while out and not out[-1].strip():
        out.pop()
    for s in sections:
        if out:
            out.append("")
        render(s, out, 0)
    return "\n".join(out) + "\n"


def assemble(base_sections, piece_sections, base_name="base"):
    """Pick one piece section for each base section and return them in base's order."""
    if len(piece_sections) != len(base_sections):
        raise MapError(
            f"{base_name}: {len(base_sections)} H2 sections, but the pieces have {len(piece_sections)}. "
            f"Counts must match")
    n = len(base_sections)
    chosen = [None] * n
    used = [False] * n
    for i in range(n):
        if piece_sections[i].text == base_sections[i].text:
            chosen[i] = i
            used[i] = True
    for i, b in enumerate(base_sections):
        if chosen[i] is not None:
            continue
        j = next((k for k, p in enumerate(piece_sections)
                  if not used[k] and p.text == b.text), None)
        if j is None and not used[i]:
            j = i
        if j is None:
            raise MapError(f"no piece for base section '{b.text}' (line {b.line})")
        chosen[i] = j
        used[j] = True
    result = []
    for i, b in enumerate(base_sections):
        p = piece_sections[chosen[i]]
        p.text = b.text  # base's title is the title of the output
        result.append(p)
    return result


def _read(path):
    with open(path, encoding="utf-8-sig") as f:
        return parse(f.read(), path)


def _write(path, header, sections):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(document(header, sections))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("stats", help="print node-shape counts as JSON")
    p.add_argument("md")
    p = sub.add_parser("unwrap", help="move single children into their parent's detail")
    p.add_argument("src")
    p.add_argument("dst")
    p = sub.add_parser("flatten", help="merge 1:1 chains inside details")
    p.add_argument("src")
    p.add_argument("dst")
    p = sub.add_parser("assemble", help="build H2 sections in base order from pieces")
    p.add_argument("files", nargs="+", metavar="FILE",
                   help="base.md piece.md [piece.md ...] out.md (at least three files)")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        if a.cmd == "stats":
            _, secs = _read(a.md)
            print(json.dumps(stats(secs), ensure_ascii=False))
        elif a.cmd in ("unwrap", "flatten"):
            header, secs = _read(a.src)
            before = stats(secs)
            (unwrap if a.cmd == "unwrap" else flatten)(secs)
            after = stats(secs)
            _write(a.dst, header, secs)
            print(json.dumps({"before": before, "after": after}, ensure_ascii=False))
        elif a.cmd == "assemble":
            if len(a.files) < 3:
                ap.error("assemble needs base.md, at least one piece, and an output path")
            base, out, pieces = a.files[0], a.files[-1], a.files[1:-1]
            header, base_secs = _read(base)
            piece_secs = []
            for pf in pieces:
                _, secs = _read(pf)
                piece_secs.extend(secs)
            result = assemble(base_secs, piece_secs, base)
            _write(out, header, result)
            print(json.dumps(stats(result), ensure_ascii=False))
    except MapError as e:
        print(f"ERROR {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
