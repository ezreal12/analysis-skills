"""Style and map-shape checks."""

import re
from pathlib import Path

from .common import COMMENT, FENCE, FRONT, INLINE, generated_line_numbers
from .patterns import (
    ALLOW_RX, AUTHOR_CLAIM, BALANCE, BANNED_HEAD, BOLD_BULLET, BULLET_LINE, CHILD_LIST_RX,
    CLOSER, CONCRETE_RX, CONNECT, DISCLAIM, EMOJI, H2_LINE, HEAD_COLON, ITEM, MAP_BOLD,
    MIN_DETAIL_ITEMS, MIN_LEAF_CHARS, MIN_LEAF_ITEMS, MIXED_RX, NAV_REF_RX, NEGATION,
    PAREN_TAG, PERSONA, PIVOT, PROMO, PUBLIC_RX, QUOTE_LINE, REF_RX, TABLE_SEP, TRIPLE, UNFINISHED,
    UNVERIFIED_RX, MODE_PUBLIC_SKIP,
)

EM = "—"


def bullet_level(indent):
    return indent // 2 + 1


def masked_lines(raw):
    def keep(match):
        return re.sub(r"[^\n]", "", match.group(0))

    text = FRONT.sub(keep, raw.lstrip("\ufeff"))
    text = COMMENT.sub(keep, text)
    text = FENCE.sub(keep, text)
    return text.split("\n")


def child_counts(indents):
    counts = []
    for position, indent in enumerate(indents):
        child, number = None, 0
        for later in indents[position + 1 :]:
            if later <= indent:
                break
            if child is None:
                child = later
            if later == child:
                number += 1
        counts.append(number)
    return counts


def quote_body(line):
    return re.sub(r"^\s*>\s?", "", line)


def concrete_items(bodies):
    items = [len(match.group(1)) for match in (ITEM.match(body) for body in bodies) if match]
    base = min(items, default=0)
    top = sum(1 for indent in items if indent == base)
    rows = [body for body in bodies if body.strip().startswith("|") and not TABLE_SEP.match(body)]
    return top + max(len(rows) - 1, 0)


def detail_chains(quotes):
    items = [(index, body) for index, body in quotes if ITEM.match(body)]
    counts = child_counts([len(ITEM.match(body).group(1)) for _, body in items])
    return [(index + 1, body.strip()[:40]) for (index, body), count in zip(items, counts) if count == 1]


def check_map_structure(raw, errors, counts):
    lines = masked_lines(raw)
    generated = generated_line_numbers(raw)
    nodes = []
    section = -1
    current = None
    for index, line in enumerate(lines):
        if H2_LINE.match(line):
            section += 1
            current = None
            continue
        match = BULLET_LINE.match(line)
        if match and section >= 0:
            current = {
                "line": index,
                "ind": len(match.group(1).expandtabs(2)),
                "sec": section,
                "text": line.strip(),
                "quote": [],
                "gen": index in generated,
            }
            nodes.append(current)
            continue
        quote = QUOTE_LINE.match(line)
        if quote and current is not None and len(quote.group(1).expandtabs(2)) > current["ind"]:
            current["quote"].append((index, quote_body(line)))

    sections = {}
    for node in nodes:
        sections.setdefault(node["sec"], []).append(node)

    max_level = leaves = missing = thin = single = chain = 0
    leaf_short = int_short = no_ref = 0
    child_list = nav_refs = no_concrete = unverified = mix = generated_nodes = 0

    for group in sections.values():
        kids = child_counts([node["ind"] for node in group])
        for node, child_count in zip(group, kids):
            if node["gen"]:
                generated_nodes += 1
                continue
            max_level = max(max_level, bullet_level(node["ind"]))
            where = f"line {node['line'] + 1}: {node['text'][:50]}"
            leaf = child_count == 0
            if leaf:
                leaves += 1
            if child_count == 1:
                single += 1
                errors.append(f"one-child node at {where}. Move the child's content into this node's detail")
            if not node["quote"]:
                missing += 1
                kind = "leaf" if leaf else "internal node"
                errors.append(f"{kind} without a > detail at {where}. Write the node's own detail")
                continue
            bodies = [body for _, body in node["quote"]]
            joined = " ".join(bodies)
            if any(CHILD_LIST_RX.match(body) for body in bodies):
                child_list += 1
                errors.append(f"child-name listing ('> - Below: ...') at {where}. Use 'Groups:' and 'Key:'")
            if NAV_REF_RX.search(joined):
                nav_refs += 1
                errors.append(f"location-only reference at {where}. Cite a README section or another map section")
            for body in bodies:
                if re.match(r"^\s*-\s*(Groups|Key)\s*:", body) and MIXED_RX.search(body):
                    mix += 1
                    errors.append(f"disguised child listing in Groups/Key at {where}")
                    break
            items = concrete_items(bodies)
            need = MIN_LEAF_ITEMS if leaf else MIN_DETAIL_ITEMS
            if items < need:
                if leaf:
                    leaf_short += 1
                else:
                    int_short += 1
                errors.append(
                    f"detail with {items} concrete item(s), needs {need} at line {node['quote'][0][0] + 1}: {node['text'][:50]}"
                )
            for line_number, text in detail_chains(node["quote"]):
                chain += 1
                errors.append(f"one-child chain inside a detail at line {line_number}: '{text}'")
            if leaf:
                letters = len(re.findall(r"[^\W_]", " ".join(bodies), re.UNICODE))
                if letters < MIN_LEAF_CHARS:
                    thin += 1
                    errors.append(f"thin leaf detail ({letters} characters, under {MIN_LEAF_CHARS}) at {where}")
                if not REF_RX.search(joined):
                    no_ref += 1
                    errors.append(f"leaf detail without a reference phrase at {where}")
                if not CONCRETE_RX.search(joined):
                    if UNVERIFIED_RX.search(joined):
                        unverified += 1
                    else:
                        no_concrete += 1
                        errors.append(
                            f"leaf detail without a concrete value at {where}. Add one, or write Unverified"
                        )

    counts["max_bullet_depth"] = max_level
    counts["leaf_bullets"] = leaves
    counts["nodes_without_detail"] = missing
    counts["thin_leaf_detail"] = thin
    counts["leaves_without_reference"] = no_ref
    counts["child_list_lines"] = child_list
    counts["navigation_only_refs"] = nav_refs
    counts["leaves_without_concrete_value"] = no_concrete
    counts["unverified_leaves"] = unverified
    counts["disguised_child_listing"] = mix
    counts["one_child_nodes"] = single
    counts["leaf_detail_under_3"] = leaf_short
    counts["internal_detail_under_2"] = int_short
    counts["detail_one_child_links"] = chain
    counts["generated_nodes"] = generated_nodes


def check_public_text(raw, errors, counts, mode):
    skip = MODE_PUBLIC_SKIP if mode == "public" else set()
    for category, _ in PUBLIC_RX:
        counts[category] = 0
    for index, line in enumerate(raw.lstrip("\ufeff").split("\n"), 1):
        masked = ALLOW_RX.sub(lambda match: " " * len(match.group(0)), line)
        masked = re.sub(r"https?://\S+", lambda match: " " * len(match.group(0)), masked)
        spans = []
        for priority, (category, regex) in enumerate(PUBLIC_RX):
            if category in skip:
                continue
            for match in regex.finditer(masked):
                spans.append((match.start(), match.end(), priority, category, match.group(0)))
        spans.sort(key=lambda item: (item[0], -(item[1] - item[0]), item[2]))
        covered = -1
        for start, end, _, category, text in spans:
            if start < covered:
                continue
            covered = end
            counts[category] += 1
            errors.append(f"{category}: '{text}' at line {index}. Remove it from public text")


def visible(text):
    text = FRONT.sub("", text)
    text = COMMENT.sub("", text)
    text = FENCE.sub("", text)
    return INLINE.sub("", text)


def paragraphs(text):
    return [
        part.strip()
        for part in re.split(r"\n\s*\n", text)
        if part.strip() and not part.lstrip().startswith(("|", "#", ">", "-", "1."))
    ]


def sentences(text):
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]


def ending(sentence):
    return sentence.rstrip(".!? ")[-3:]


def check(path, mode="showcase"):
    raw = Path(path).read_text(encoding="utf-8")
    is_readme = Path(path).name.lower().startswith("readme")
    body = visible(raw)
    errors, warns, counts = [], [], {}

    def hits(regex, text=body):
        return list(regex.finditer(text))

    def line_of(text, position):
        return text.count("\n", 0, position) + 1

    if not is_readme and not raw.lstrip("\ufeff").startswith("---"):
        errors.append("a map source must start with its front matter. Delete the authoring note")
    if "AUTHORING NOTE" in raw:
        errors.append("the authoring note is still in the file. Delete it")
    if "<!-- mode:" in raw:
        errors.append("a leftover template mode marker is in the file. Delete the inactive mode block")
    for match in hits(EMOJI):
        errors.append(f"emoji or symbol '{match.group(0)}' at line {line_of(body, match.start())}")
    for match in hits(BANNED_HEAD):
        errors.append(f"banned heading: {match.group(0).strip()}")
    if is_readme:
        for match in hits(HEAD_COLON):
            errors.append(f"heading with colon subtitle: {match.group(0).strip()[:70]}")
    head_zone = re.findall(r"^#{1,6} .*$|^title:.*$|^description:.*$", FRONT.sub(lambda m: m.group(0), raw), re.M)
    for heading in head_zone:
        if PERSONA.search(heading):
            errors.append(f"reader role in heading or title: {heading.strip()[:70]}")
    for match in re.finditer(r"\[([^\]]+)\]\(", body):
        if PERSONA.search(match.group(1)):
            errors.append(f"reader role in link text: {match.group(1)}")
    for match in hits(UNFINISHED):
        errors.append(f"unfinished wording '{match.group(0)}' at line {line_of(body, match.start())}")

    bold = hits(BOLD_BULLET)
    counts["bold_label_bullets"] = len(bold)
    if is_readme and len(bold) > 5:
        errors.append(f"{len(bold)} bold-label bullets (limit 5). Use prose or a table")
    elif len(bold) > 2:
        warns.append(f"{len(bold)} bold-label bullets")

    for name, regex in (
        ("authorship claim", AUTHOR_CLAIM),
        ("closing formula", CLOSER),
        ("promotional adjective", PROMO),
        ("pivot sentence", PIVOT),
        ("empty balance sentence", BALANCE),
    ):
        found = hits(regex)
        counts[name] = len(found)
        for match in found:
            warns.append(f"{name} '{match.group(0)[:40]}' at line {line_of(body, match.start())}")

    negations = hits(NEGATION)
    counts["negation_pairs"] = len(negations)
    if len(negations) > 1:
        warns.append(f"{len(negations)} negation pairs (limit 1 per document)")

    disclaimers = hits(DISCLAIM)
    counts["disclaimer_phrases"] = len(disclaimers)
    if len(disclaimers) > 1:
        warns.append(f"disclaimer phrase repeated {len(disclaimers)} times. Say it once")

    tags = {}
    for match in PAREN_TAG.finditer(body):
        tags[match.group(1)] = tags.get(match.group(1), 0) + 1
    for tag, count in tags.items():
        if count >= 3:
            warns.append(f"parenthesis tag '({tag})' repeated {count} times")

    prose = paragraphs(body)
    em_over = triple_paras = 0
    for paragraph in prose:
        if paragraph.count(EM) > 1:
            em_over += 1
        if len(TRIPLE.findall(paragraph)) >= 2:
            triple_paras += 1
        ends = [ending(sentence) for sentence in sentences(paragraph)]
        run = best = 1
        for first, second in zip(ends, ends[1:]):
            run = run + 1 if first == second else 1
            best = max(best, run)
        if best >= 4:
            warns.append(f"{best} sentences in a row end the same way: {paragraph[:40]}...")
    counts["paragraphs_with_two_em_dashes"] = em_over
    counts["paragraphs_with_two_triples"] = triple_paras
    counts["paragraph_count"] = len(prose)
    if em_over:
        warns.append(f"{em_over} paragraph(s) with more than one em dash")
    if triple_paras:
        warns.append(f"{triple_paras} paragraph(s) with two or more three-item lists")

    openings = [CONNECT.match(paragraph).group(1) if CONNECT.match(paragraph) else None for paragraph in prose]
    for index in range(len(openings) - 2):
        if openings[index] and openings[index] == openings[index + 1] == openings[index + 2]:
            warns.append(f"three paragraphs in a row open with '{openings[index]}'")
            break

    if not is_readme:
        map_bold = hits(MAP_BOLD, FENCE.sub("", COMMENT.sub("", raw)))
        counts["bold_label_lines_in_details"] = len(map_bold)
        if len(map_bold) > 10:
            warns.append(f"{len(map_bold)} bold-label lines inside details. Use tables, steps, or plain bullets")
        for match in re.finditer(r"^\s*[-*]\s+(.{61,})$", FRONT.sub("", raw), re.M):
            warns.append(f"node label longer than 60 characters: {match.group(1)[:50]}...")
        check_map_structure(raw, errors, counts)

    check_public_text(raw, errors, counts, mode)
    last = re.findall(r"^#{2,3} (.+)$", body, re.M)
    if is_readme and last and re.search(r"summary|conclusion|wrap-?up", last[-1], re.I):
        warns.append(f"last section looks like a summary: {last[-1]}")
    return errors, warns, counts
