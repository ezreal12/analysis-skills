#!/usr/bin/env python3
"""Count the style patterns that make a portfolio README or markmap read as machine-written.

Usage:
  python check_style.py <file.md> [<file.md> ...] [--json counts.json]

Files named README*.md are checked as READMEs, every other .md as a markmap source.
The patterns come from references/writing-guide.md (rules 30-41). A single hit proves nothing:
the script prints counts so that a before/after table can be kept, and fails only on
patterns that are never acceptable.

Errors (exit 1):
  - emoji or checkmark symbols outside code
  - a banned heading: 내가 한 일, 개요, 핵심, 주요 기능, 기대 효과, 마치며, 결론, 요약
  - a heading with a colon subtitle ("X: Y") in a README
  - a reader persona in a title or link text (면접관 관점, 신규 합류 개발자 관점, 면접관용)
  - more than 5 bold-label bullets ("- **label**: text") in one README
  - an unfinished-work word in visible text (작성 예정, TODO: 인터뷰)
Warnings (printed with counts, to be judged one by one):
  - authorship claims (직접 확인해, 모두 직접 만들), repeated disclaimers, repeated parenthesis tags
  - negation pairs, "the key is" sentences, closing formulas, promotional adjectives
  - four or more sentences in a row with the same ending, three paragraphs in a row opening with the same connective
  - em dashes beyond one per paragraph, three-item lists, bold-label blocks in map details
"""
import argparse
import json
import re
import sys
from pathlib import Path

FENCE = re.compile(r"^\s*```.*?^\s*```", re.M | re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)
FRONT = re.compile(r"\A---\n.*?\n---\n", re.S)
INLINE = re.compile(r"`[^`\n]+`")
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⭕✅❌✔✖→⇒]")
BANNED_HEAD = re.compile(r"^#{1,4}\s*(내가 한 일|개요|핵심|주요 기능|기대 효과|마치며|결론|요약|Overview|Summary)\s*$", re.M)
HEAD_COLON = re.compile(r"^(#{2,4})\s+[^\n:]{2,}:\s+\S.*$", re.M)
PERSONA = re.compile(r"면접관\s*(관점|용|시점)|신규\s*합류\s*(개발자)?\s*(관점|용)|채용\s*담당자\s*관점")
UNFINISHED = re.compile(r"작성 예정|TODO: ?인터뷰|\[확인 필요|\{\{|\}\}")
BOLD_BULLET = re.compile(r"^\s*[-*]\s+\*\*[^*\n]+\*\*\s*[:：]", re.M)
AUTHOR_CLAIM = re.compile(r"직접 (확인해|만들었|작성했|구현했)|모두 직접|전부 직접|혼자 힘으로")
NEGATION = re.compile(r"[가-힣A-Za-z0-9 ]+(이|가) 아니라 |단순한 .{1,20}(를|을) 넘어|(이|가) 아닙니다\.|인가 .{1,15}인가")
PIVOT = re.compile(r"(핵심은|중요한 것은|문제는|관건은|답은) [^.\n]{3,60}(입니다|이다)\.")
CLOSER = re.compile(r"결국 .{0,30}(이어집니다|이어진다|귀결)|시사하는 바|할 때입니다|하는 이유입니다|중장기적으로|향후 .{0,20}기대")
PROMO = re.compile(r"견고한|원활한|강력한|혁신적|획기적|체계적인|효과적인|다양한|안정적으로|완성도 높은|뛰어난|최적화된")
BALANCE = re.compile(r"(한계|과제)도 (분명|존재|남아)")
DISCLAIM = re.compile(r"다시 실행하지 않았|직접 세었|직접 확인")
PAREN_TAG = re.compile(r"\(([^()\n]{2,12} 기준)\)")
CONNECT = re.compile(r"^(또한|따라서|그러나|하지만|한편|이처럼|결과적으로|그 결과|이를 통해)\b")
EM = "—"
TRIPLE = re.compile(r"[가-힣A-Za-z0-9]+, [가-힣A-Za-z0-9 ]{1,14}, [가-힣A-Za-z0-9 ]{1,14}(을|를|이|가|은|는|와|과|로|으로|까지)")
MAP_BOLD = re.compile(r"^\s*>\s*\*\*[^*\n]+\*\*\s*[:：]", re.M)


def visible(text):
    text = FRONT.sub("", text)
    text = COMMENT.sub("", text)
    text = FENCE.sub("", text)
    return INLINE.sub("", text)


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip() and not p.lstrip().startswith(("|", "#", ">", "-", "1."))]


def sentences(p):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", p) if s.strip()]


def ending(s):
    s = s.rstrip(".!? ")
    return s[-3:]


def check(path):
    raw = Path(path).read_text(encoding="utf-8")
    is_readme = Path(path).name.lower().startswith("readme")
    body = visible(raw)
    errors, warns, counts = [], [], {}

    def hits(rx, text=body):
        return [m for m in rx.finditer(text)]

    def line_of(text, pos):
        return text.count("\n", 0, pos) + 1

    if not is_readme and not raw.lstrip("﻿").startswith("---"):
        errors.append("a map source must start with its front matter. Delete the template's 작성 메모 comment")
    if "작성 메모" in raw:
        errors.append("the template's 작성 메모 comment is still in the file. Delete it")
    for m in hits(EMOJI):
        errors.append(f"emoji/symbol '{m.group(0)}' at line {line_of(body, m.start())}")
    for m in hits(BANNED_HEAD):
        errors.append(f"banned heading: {m.group(0).strip()}")
    if is_readme:
        for m in hits(HEAD_COLON):
            errors.append(f"heading with colon subtitle: {m.group(0).strip()[:70]}")
    head_zone = re.findall(r"^#{1,6} .*$|^title:.*$|^description:.*$", FRONT.sub(lambda m: m.group(0), raw), re.M)
    for h in head_zone:
        if PERSONA.search(h):
            errors.append(f"reader persona in heading/title: {h.strip()[:70]}")
    for m in re.finditer(r"\[([^\]]+)\]\(", body):
        if PERSONA.search(m.group(1)):
            errors.append(f"reader persona in link text: {m.group(1)}")
    for m in hits(UNFINISHED):
        errors.append(f"unfinished wording '{m.group(0)}' at line {line_of(body, m.start())}")

    bold = hits(BOLD_BULLET)
    counts["굵은 라벨 불릿"] = len(bold)
    if is_readme and len(bold) > 5:
        errors.append(f"{len(bold)} bold-label bullets (limit 5). Turn them into prose or a table with column names")
    elif len(bold) > 2:
        warns.append(f"{len(bold)} bold-label bullets")

    for name, rx in (("authorship claim", AUTHOR_CLAIM), ("closing formula", CLOSER), ("promotional adjective", PROMO),
                     ("pivot sentence", PIVOT), ("empty balance sentence", BALANCE)):
        for m in hits(rx):
            warns.append(f"{name} '{m.group(0)[:40]}' at line {line_of(body, m.start())}")
        counts[name] = len(hits(rx))
    neg = hits(NEGATION)
    counts["부정 대구"] = len(neg)
    if len(neg) > 1:
        warns.append(f"{len(neg)} negation pairs (limit 1 per document): " + " / ".join(m.group(0).strip()[:30] for m in neg[:4]))
    disc = hits(DISCLAIM)
    counts["면책 문구"] = len(disc)
    if len(disc) > 1:
        warns.append(f"disclaimer phrase repeated {len(disc)} times. Say it once, in one place")
    tags = {}
    for m in PAREN_TAG.finditer(body):
        tags[m.group(1)] = tags.get(m.group(1), 0) + 1
    for t, n in tags.items():
        if n >= 3:
            warns.append(f"parenthesis tag '({t})' repeated {n} times. State the basis once at the top")

    paras = paragraphs(body)
    em_over = 0
    runs_over = 0
    triple_paras = 0
    for p in paras:
        if p.count(EM) > 1:
            em_over += 1
        if len(TRIPLE.findall(p)) >= 2:
            triple_paras += 1
        ends = [ending(s) for s in sentences(p)]
        run = best = 1
        for a, b in zip(ends, ends[1:]):
            run = run + 1 if a == b else 1
            best = max(best, run)
        if best >= 4:
            runs_over += 1
            warns.append(f"{best} sentences in a row end the same way: {p[:40]}...")
    counts["대시가 2개 이상인 문단"] = em_over
    counts["3항 열거가 2회 이상인 문단"] = triple_paras
    counts["문단 수"] = len(paras)
    if em_over:
        warns.append(f"{em_over} paragraph(s) with more than one em dash")
    if triple_paras:
        warns.append(f"{triple_paras} paragraph(s) with two or more three-item lists")
    opens = [(CONNECT.match(p).group(1) if CONNECT.match(p) else None) for p in paras]
    for i in range(len(opens) - 2):
        if opens[i] and opens[i] == opens[i + 1] == opens[i + 2]:
            warns.append(f"three paragraphs in a row open with '{opens[i]}'")
            break

    if not is_readme:
        mb = hits(MAP_BOLD, FENCE.sub("", COMMENT.sub("", raw)))
        counts["상세의 굵은 라벨 줄"] = len(mb)
        if len(mb) > 10:
            warns.append(f"{len(mb)} bold-label lines inside node details. Use tables, steps or plain bullets")
        for m in re.finditer(r"^\s*[-*]\s+(.{61,})$", FRONT.sub("", raw), re.M):
            warns.append(f"node label longer than 60 chars: {m.group(1)[:50]}...")
    last = re.findall(r"^#{2,3} (.+)$", body, re.M)
    if is_readme and last and re.search(r"요약|결론|마치며|정리", last[-1]):
        warns.append(f"last section looks like a summary: {last[-1]}")
    return errors, warns, counts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    total_err = 0
    allc = {}
    for f in a.files:
        errors, warns, counts = check(f)
        print(f"== {f}")
        for e in errors:
            print("ERROR", e)
        for w in warns:
            print("WARN ", w)
        print("counts:", ", ".join(f"{k}={v}" for k, v in counts.items()))
        total_err += len(errors)
        allc[f] = counts
    if a.json:
        Path(a.json).write_text(json.dumps(allc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nSummary: {total_err} error(s)")
    print("OK: no hard style errors." if not total_err else "FAIL: fix every ERROR.")
    sys.exit(1 if total_err else 0)


if __name__ == "__main__":
    main()
