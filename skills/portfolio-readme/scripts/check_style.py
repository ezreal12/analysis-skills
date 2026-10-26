#!/usr/bin/env python3
r"""Count the style patterns that make a portfolio README or markmap read as machine-written,
and fail on the hard rules.

Usage:
  python check_style.py <file.md> [<file.md> ...] [--json counts.json]

Files named README*.md are checked as READMEs, every other .md as a markmap source.
The style patterns come from references/writing-guide.md. Warnings are only counted and judged one
by one, so a before/after table can be kept. Errors exit 1, and each one names its line.

Errors (exit 1), README and maps:
  - emoji or checkmark symbols outside code
  - a banned heading: 내가 한 일, 개요, 핵심, 주요 기능, 기대 효과, 마치며, 결론, 요약
  - a heading with a colon subtitle ("X: Y") in a README
  - a reader persona in a title or link text (면접관 관점, 신규 합류 개발자 관점, 면접관용)
  - more than 5 bold-label bullets ("- **label**: text") in one README
  - an unfinished-work word in visible text (작성 예정, TODO: 인터뷰)
  - a public-text pattern (PUBLIC_RULES below), one error per match, read on the whole file:
      내부 자료 인용: 분석 기록, 재실행 기록, 작업 일지, 학습 기록, 교훈 + 숫자, 커밋 메시지,
                      커밋 기록, 메모 (「메모리」는 허용), 원장
      파일 이름과 확장자: .json .npk .apk .obb .pyc .py .md .cpp .so .db .sqlite
      도구 버전 숫자: CPython 3.N, Python 2.7, Python 3.N, Ghidra N, HAR 1.N, API NN, vN.N.N
                      (「Android N」는 허용)
      명령과 도구 호출: adb , am force-stop, git (commit|push|log|rev-list), curl , ssh
      AI 관련 서술: AI (영문 단어 경계), LLM, Claude, Codex, MCP, 에이전트, 모델이 답,
                    가짜 (증거|근거) ID, 증거 등급, 증거 게이트, Evidence ID, rea-agents
      운영 어휘: 작업 일지, 학습 기록, 교훈 N, 반복 규칙 승격
      우회 서술: 우회, 검사를? 건너뛰, 서명을? (피|우회), 변조, 치트
      9월: 9월
      이력 수치: 커밋 N개, N번째 커밋, 커밋 제목, 커밋 해시, 7자리 이상 16진수 해시
      에러 식별자: EINVAL, TypeError, [A-Z][a-z]+Error
      설정 키: Enable[A-Z]\w+
      주소: N.N.N.N, localhost, 127.0.0.1
      파일 경로: [A-Za-z]:\, /home/, Android/data
      예외: 「방 모델」은 허용. 「요청」은 패턴이 없어 검사하지 않는다(HTTP·RPC 기술어 문맥 허용).
Errors, maps only:
  - a node with exactly one child bullet (a 1:1 link). Move the child's content into the node's detail
  - a node (leaf or internal) with no `>` quote of its own directly under the bullet (the quote must
    be indented deeper than the bullet and follow it, blank lines allowed)
  - a leaf detail with fewer than 3 concrete items, or an internal-node detail with fewer than 2
    (top-level list items and table data rows; prose lines and the table header do not count)
  - a 1:1 link inside a detail (a list item in a `>` block with exactly one child item)
  - a leaf detail with fewer than 40 letters or digits (Hangul, Latin, digits; markup and spaces not
    counted). Such a leaf carries too little information to answer a follow-up question
  - a leaf detail with no reference phrase: a 「...」 citation, a "... 절" section reference, or a
    link. The reference says where the content comes from and lets a reader re-check it
Warnings (printed with counts, to be judged one by one):
  - authorship claims (직접 확인해, 모두 직접 만들), repeated disclaimers, repeated parenthesis tags
  - negation pairs, "the key is" sentences, closing formulas, promotional adjectives
  - four or more sentences in a row with the same ending, three paragraphs in a row opening with the same connective
  - em dashes beyond one per paragraph, three-item lists, bold-label blocks in map details
  - map files only: a node label longer than 60 characters
Depth is not checked. Bullet level (indent divided by two, plus one; a top-level bullet under ## is level 1)
is printed as a count only (최대 불릿 깊이). It is a result, not a pass or fail condition.
Node-shape and leaf rules are checked on the lines as written. Front matter, <!-- --> comments and fenced
code are blanked out first, so line numbers in messages match the file. The public-text rules read the
whole file, comments included, because nothing internal may reach the public text.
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
H2_LINE = re.compile(r"^##\s+\S")
BULLET_LINE = re.compile(r"^(\s*)[-*]\s+\S")
QUOTE_LINE = re.compile(r"^(\s*)>")
ITEM = re.compile(r"^(\s*)(?:[-*]|\d+[.)])\s+\S")  # 목록 항목(불릿 또는 번호)
TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{2,}[\s:|-]*$")  # 표의 구분 행
# 공개 텍스트 금지 패턴(README와 맵 모두). 범주마다 패턴 목록이 있고, 범주 순서가 겹침 판정의 우선순위다.
PUBLIC_RULES = (
    ("내부 자료 인용", (r"분석 기록", r"재실행 기록", r"작업 일지", r"학습 기록", r"교훈\s*\d+",
                    r"커밋 메시지", r"커밋 기록", r"메모(?!리)", r"원장")),
    ("파일 이름과 확장자", (r"\.(?:json|npk|apk|obb|pyc|py|md|cpp|so|db|sqlite)(?![A-Za-z0-9_])",)),
    ("도구 버전 숫자", (r"CPython 3\.\d+", r"Python 2\.7", r"Python 3\.\d+", r"Ghidra \d", r"HAR 1\.\d",
                    r"API \d{2}", r"v\d+\.\d+\.\d+")),
    ("명령과 도구 호출", (r"(?<![A-Za-z0-9_])adb ", r"am force-stop",
                      r"(?<![A-Za-z0-9_])git (?:commit|push|log|rev-list)", r"(?<![A-Za-z0-9_])curl ",
                      r"(?<![A-Za-z0-9_])ssh ")),
    ("AI 관련 서술", (r"(?<![A-Za-z])AI(?![A-Za-z])", r"(?<![A-Za-z])LLM(?![A-Za-z])", r"Claude", r"Codex",
                    r"(?<![A-Za-z])MCP(?![A-Za-z])", r"에이전트", r"모델이 답", r"가짜 (?:증거|근거) ID",
                    r"증거 등급", r"증거 게이트", r"Evidence ID", r"rea-agents")),
    ("운영 어휘", (r"작업 일지", r"학습 기록", r"교훈\s*\d+", r"반복 규칙 승격")),
    ("우회 서술", (r"우회", r"검사를? 건너뛰", r"서명을? (?:피|우회)", r"변조", r"치트")),
    ("9월", (r"9월",)),
    ("이력 수치", (r"커밋 \d+개", r"\d+번째 커밋", r"커밋 제목", r"커밋 해시",
                r"(?<![0-9a-z])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,40}(?![0-9A-Za-z])")),
    ("에러 식별자", (r"EINVAL", r"TypeError", r"[A-Z][a-z]+Error(?![A-Za-z0-9_])")),
    ("설정 키", (r"Enable[A-Z]\w+",)),
    ("주소", (r"(?<!\d)(?<!\d\.)\d{1,3}(?:\.\d{1,3}){3}(?!\d)(?!\.\d)", r"localhost", r"127\.0\.0\.1")),
    ("파일 경로", (r"[A-Za-z]:\\", r"/home/", r"Android/data")),
)
PUBLIC_ALLOWED = (r"방 모델", r"메모리", r"Android \d+")  # 허용 예외: 검사 전에 공백으로 가린다
PUBLIC_RX = [(cat, re.compile("|".join(f"(?:{p})" for p in pats))) for cat, pats in PUBLIC_RULES]

# --mode public: the source is public, so file names and paths are allowed (blob links). showcase (default): banned.
MODE = "showcase"
MODE_PUBLIC_SKIP = {"파일 이름과 확장자", "파일 경로"}
ALLOW_RX = re.compile("|".join(f"(?:{p})" for p in PUBLIC_ALLOWED))
MIN_LEAF_CHARS = 40
MIN_DETAIL_ITEMS = 2  # 내부 노드 상세(`>` 블록)의 구체 항목 최소 개수
MIN_LEAF_ITEMS = 3    # 잎 상세의 구체 항목 최소 개수
# 잎 상세 근거 문구: 「...」 인용, "... 절" 절 참조, 또는 링크 중 하나 이상
REF_RX = re.compile(r"「[^」]+」|https?://\S+|\S+ 절(?![차대반정실망친])")
# 규칙 A: 자식 이름 나열 금지
CHILD_LIST_RX = re.compile(r"^\s*-\s*아래\s*[:：]")
# 규칙 B: 자기 위치 안내 금지
NAV_REF_RX = re.compile(r"지도 위치\s*[:：]|같은 절 안의|「[^」]+」\s*절 안의")
# 규칙 C: 구체 값 신호(숫자, 코드, 인용 값, 링크) 또는 확인 안 됨
CONCRETE_RX = re.compile(r"[0-9]|`[^`\n]+`|\"[^\"]{2,}\"|'[^']{2,}'|https?://")
UNVERIFIED_RX = re.compile(r"확인 안 됨")
# 규칙 D: 「...」 인용 제목
TITLE_RX = re.compile(r"「([^」]+)」")
# 규칙 E: 묶음/핵심에서 자식 나열을 위장하는 표현 금지
MIXED_RX = re.compile(r"아래 항목|갈래로 묶는다|부터 .{1,40}까지 .{0,12}갈래")


def bullet_level(indent):
    """두 칸 들여쓰기 = 한 단계. H2 바로 아래 최상위 불릿이 1단계."""
    return indent // 2 + 1


def masked_lines(raw):
    """Lines of a map file with front matter, comments and fenced code blanked (line numbers kept)."""
    def keep(m):
        return re.sub(r"[^\n]", "", m.group(0))
    text = FRONT.sub(keep, raw.lstrip("﻿"))
    text = COMMENT.sub(keep, text)
    text = FENCE.sub(keep, text)
    return text.split("\n")


def child_counts(indents):
    """Direct child count of each item, given the items' indents in document order.
    A child is an item indented deeper than its parent, before any item at the parent's level.
    Direct children are the items at the indent of the first child."""
    counts = []
    for k, ind in enumerate(indents):
        child = None
        n = 0
        for j in range(k + 1, len(indents)):
            if indents[j] <= ind:
                break
            if child is None:
                child = indents[j]
            if indents[j] == child:
                n += 1
        counts.append(n)
    return counts


def quote_body(line):
    """The text of a quote line after its `>` marker. Inner indentation is kept."""
    return re.sub(r"^\s*>\s?", "", line)


def concrete_items(bodies):
    """Concrete items in one detail: top-level list items plus table data rows.
    The table header row and separator row are not items."""
    items = [len(m.group(1)) for m in (ITEM.match(b) for b in bodies) if m]
    base = min(items, default=0)
    top = sum(1 for ind in items if ind == base)
    rows = [b for b in bodies if b.strip().startswith("|") and not TABLE_SEP.match(b)]
    table = max(len(rows) - 1, 0)
    return top + table


def detail_chains(quotes):
    """(line number, text) of each list item inside one detail that has exactly one child item (a 1:1 link).
    `quotes` is the node's list of (line index, body) pairs."""
    items = [(i, b) for i, b in quotes if ITEM.match(b)]
    counts = child_counts([len(ITEM.match(b).group(1)) for _, b in items])
    return [(i + 1, b.strip()[:40]) for (i, b), c in zip(items, counts) if c == 1]


def check_map_structure(raw, errors, warns, counts):
    """Node-shape and leaf-quote rules for a markmap source (see the module docstring)."""
    lines = masked_lines(raw)
    nodes = []  # dicts: line index, indent, section no, text, detail lines (index, body)
    sec = -1
    sec_title = ""
    cur = None
    for i, ln in enumerate(lines):
        if H2_LINE.match(ln):
            sec += 1
            sec_title = ln.strip()[3:].strip()
            cur = None
            continue
        m = BULLET_LINE.match(ln)
        if m and sec >= 0:
            cur = {"line": i, "ind": len(m.group(1).expandtabs(2)), "sec": sec,
                   "sec_title": sec_title, "text": ln.strip(), "quote": []}
            nodes.append(cur)
            continue
        qm = QUOTE_LINE.match(ln)
        if qm and cur is not None and len(qm.group(1).expandtabs(2)) > cur["ind"]:
            cur["quote"].append((i, quote_body(ln)))

    by_sec = {}
    for n in nodes:
        by_sec.setdefault(n["sec"], []).append(n)
    max_level = leaves = missing = thin = single = chain = 0
    leaf_short = int_short = no_ref = 0
    child_list = nav_refs = no_concrete = unverified = mix = 0
    for group in by_sec.values():
        kids = child_counts([n["ind"] for n in group])
        for n, k in zip(group, kids):
            max_level = max(max_level, bullet_level(n["ind"]))
            where = f"line {n['line'] + 1}: {n['text'][:50]}"
            leaf = k == 0
            if leaf:
                leaves += 1
            if k == 1:
                single += 1
                errors.append(f"node with exactly one child at {where}. "
                              f"Move the child's content into this node's detail")
            if not n["quote"]:
                missing += 1
                kind = "leaf bullet" if leaf else "internal node"
                errors.append(f"{kind} without a > quote directly under it at {where}. "
                              f"Write the node's own detail: what it groups and what is under it")
                continue
            bodies = [b for _, b in n["quote"]]
            joined = " ".join(b for _, b in n["quote"])
            if any(CHILD_LIST_RX.match(b) for b in bodies):
                child_list += 1
                errors.append(f"child-name listing ('> - 아래: ...') at {where}. "
                              f"Write '묶음:' (the question this branch answers) and '핵심:' (the key fact)")
            if NAV_REF_RX.search(joined):
                nav_refs += 1
                errors.append(f"navigation-only reference at {where}. Cite a README section or table, "
                              f"or a different map section that states the fact")
            for b in bodies:
                if re.match(r"^\s*-\s*(묶음|핵심)\s*:", b) and MIXED_RX.search(b):
                    mix += 1
                    errors.append(f"disguised child listing in 묶음/핵심 at {where}. "
                                  f"State the question this branch answers, or one real fact of it")
                    break
            items = concrete_items(bodies)
            need = MIN_LEAF_ITEMS if leaf else MIN_DETAIL_ITEMS
            if items < need:
                if leaf:
                    leaf_short += 1
                else:
                    int_short += 1
                errors.append(f"detail with {items} concrete item(s), needs {need} "
                              f"(list items or table rows) at line {n['quote'][0][0] + 1}: {n['text'][:50]}")
            for line_no, text in detail_chains(n["quote"]):
                chain += 1
                errors.append(f"1:1 link inside a detail at line {line_no}: '{text}' has exactly one child item. "
                              f"Merge the child into this item: keep the label line, then list its content items")
            if leaf:
                n_chars = len(re.findall(r"[가-힣A-Za-z0-9]", " ".join(b for _, b in n["quote"])))
                if n_chars < MIN_LEAF_CHARS:
                    thin += 1
                    errors.append(f"thin leaf quote ({n_chars} chars, under {MIN_LEAF_CHARS}) at {where}. "
                                  f"Add what it means, a value, an example, or where it comes from")
                if not REF_RX.search(joined):
                    no_ref += 1
                    errors.append(f"leaf detail without a reference phrase (「...」 citation, '... 절' reference, or a link) at {where}. ")
                if not CONCRETE_RX.search(joined):
                    if UNVERIFIED_RX.search(joined):
                        unverified += 1
                    else:
                        no_concrete += 1
                        errors.append(f"leaf detail without a concrete value (digit, code, quoted value, or link) at {where}. "
                                      f"Add one, or write 확인 안 됨 when the fact is genuinely unknown")

    counts["최대 불릿 깊이"] = max_level
    counts["잎 불릿"] = leaves
    counts["상세 없는 노드"] = missing
    counts["얇은 잎 인용"] = thin
    counts["근거 문구 없는 잎"] = no_ref
    counts["자식 나열 줄"] = child_list
    counts["자기 위치 안내"] = nav_refs
    counts["구체 값 없는 잎"] = no_concrete
    counts["확인 안 됨 잎"] = unverified
    counts["위장 나열 줄"] = mix
    counts["자식 1개 노드"] = single
    counts["잎 상세 3개 미만"] = leaf_short
    counts["내부 상세 2개 미만"] = int_short
    counts["상세 안 1:1 연결"] = chain


def check_public_text(raw, errors, counts):
    """PUBLIC_RULES on the whole file (README and maps, comments included). One error per match.
    On one line, a match that overlaps an earlier-reported match is the same content and is not reported again."""
    skip = MODE_PUBLIC_SKIP if MODE == "public" else set()
    for cat, _ in PUBLIC_RX:
        counts[cat] = 0
    for i, ln in enumerate(raw.lstrip("﻿").split("\n"), 1):
        masked = ALLOW_RX.sub(lambda m: " " * len(m.group(0)), ln)
        spans = []
        for k, (cat, rx) in enumerate(PUBLIC_RX):
            if cat in skip:
                continue
            for m in rx.finditer(masked):
                spans.append((m.start(), m.end(), k, cat, m.group(0)))
        spans.sort(key=lambda s: (s[0], -(s[1] - s[0]), s[2]))
        covered = -1
        for start, end, _, cat, text in spans:
            if start < covered:
                continue
            covered = end
            counts[cat] += 1
            errors.append(f"{cat}: '{text}' at line {i}. Remove it from the public text")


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
        check_map_structure(raw, errors, warns, counts)
    check_public_text(raw, errors, counts)
    last =re.findall(r"^#{2,3} (.+)$", body, re.M)
    if is_readme and last and re.search(r"요약|결론|마치며|정리", last[-1]):
        warns.append(f"last section looks like a summary: {last[-1]}")
    return errors, warns, counts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json")
    ap.add_argument("--mode", choices=["showcase", "public"], default="showcase",
                    help="showcase: no file names or paths (default). public: file names and paths allowed (source is public)")
    a = ap.parse_args()
    global MODE
    MODE = a.mode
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
