"""Regular expressions shared by the style and repo checks."""

import re

EMOJI = re.compile(
    "[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B55\u2705\u274C\u2714\u2716\u2192\u21D2]"
)
BANNED_HEAD = re.compile(
    r"^#{1,4}\s*(What I did|Overview|Key features|Expected impact|Conclusion|Summary|Wrap-up)\s*$",
    re.M | re.I,
)
HEAD_COLON = re.compile(r"^(#{2,4})\s+[^\n:]{2,}:\s+\S.*$", re.M)
PERSONA = re.compile(
    r"interviewer'?s?\s*(perspective|view|angle)"
    r"|new\s+(team\s+)?member'?s?\s*(perspective|view)"
    r"|hiring\s+manager'?s?\s*perspective"
    r"|for\s+interviewers",
    re.I,
)
UNFINISHED = re.compile(
    r"\{\{|\}\}|\[needs? (verification|check|review)\]|to be written|\bTBD\b|\bTODO: ?interview",
    re.I,
)
BOLD_BULLET = re.compile(r"^\s*[-*]\s+\*\*[^*\n]+\*\*\s*[:：]", re.M)
AUTHOR_CLAIM = re.compile(
    r"I (built|wrote|implemented|verified|made) (it|this) myself"
    r"|all by myself|on my own|entirely by myself",
    re.I,
)
NEGATION = re.compile(
    r"\bnot (just|only)\b.{0,60}\bbut\b|\bmore than just\b|isn't .{1,25}, it's\b|\bnot .{1,25} but rather\b",
    re.I,
)
PIVOT = re.compile(r"\b(the key|the point|the answer|the issue|what matters) is\b", re.I)
CLOSER = re.compile(
    r"\bin conclusion\b|\bultimately\b|\bthe takeaway\b|\bmoving forward\b|\bit is worth noting\b|\bthe implications\b",
    re.I,
)
PROMO = re.compile(
    r"\brobust\b|\bseamless\b|\bpowerful\b|\binnovative\b|\bcutting-edge\b|\bcomprehensive\b"
    r"|\beffective\b|\bstate-of-the-art\b|\bleverage\b|\bholistic\b|\bworld-class\b",
    re.I,
)
BALANCE = re.compile(r"\b(limitations|challenges) (also )?(exist|remain)\b", re.I)
DISCLAIM = re.compile(r"\bdid not re-?run\b|\bnot re-?run\b|\bcounted by hand\b", re.I)
PAREN_TAG = re.compile(r"\(([^()\n]{2,20}) (basis|measured|as of)\)", re.I)
CONNECT = re.compile(
    r"^(Also|Therefore|However|Moreover|In addition|As a result|Meanwhile|Ultimately|Thus|Furthermore)\b",
    re.M,
)
TRIPLE = re.compile(r"\b[\w-]+, [\w -]{1,20}, and [\w-]+\b", re.I)
MAP_BOLD = re.compile(r"^\s*>\s*\*\*[^*\n]+\*\*\s*[:：]", re.M)
H2_LINE = re.compile(r"^##\s+\S")
BULLET_LINE = re.compile(r"^(\s*)[-*]\s+\S")
QUOTE_LINE = re.compile(r"^(\s*)>")
ITEM = re.compile(r"^(\s*)(?:[-*]|\d+[.)])\s+\S")
TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{2,}[\s:|-]*$")

REF_RX = re.compile(r"「[^」]+」|https?://\S+|\S+\s+section\b|\"[^\"]+\"\s+section", re.I)
UNVERIFIED_RX = re.compile(r"\bUnverified\b", re.I)
CONCRETE_RX = re.compile(r'[0-9]|`[^`\n]+`|https?://')
CHILD_LIST_RX = re.compile(r"^\s*-\s*Below\s*[:：]", re.I)
NAV_REF_RX = re.compile(
    r"map location\s*[:：]|in the same section|item [`'\"].+?[`'\"] under", re.I
)
MIXED_RX = re.compile(r"\bitems? below\b|\bgroups? the branches\b|\bthree branches below\b", re.I)

MIN_LEAF_CHARS = 40
MIN_DETAIL_ITEMS = 2
MIN_LEAF_ITEMS = 3

# Public-text rules. Category order is the overlap priority.
PUBLIC_RULES = (
    (
        "internal citations",
        (
            r"analysis note", r"re-?run log", r"work log", r"learning note",
            r"lesson\s*\d+", r"commit message", r"commit log", r"facts ledger", r"ledger",
        ),
    ),
    (
        "file name or extension",
        (r"\.(?:json|yaml|yml|toml|ini|cfg|npk|apk|obb|pyc|py|md|cpp|java|kt|js|ts|go|rs|rb|php|cs|sh|ps1|so|db|sqlite)(?![A-Za-z0-9_])",),
    ),
    (
        "tool version",
        (r"CPython 3\.\d+", r"Python 2\.7", r"Python 3\.\d+", r"Ghidra \d", r"HAR 1\.\d",
         r"API \d{2}", r"v\d+\.\d+\.\d+"),
    ),
    (
        "command or tool call",
        (r"(?<![A-Za-z0-9_])adb ", r"am force-stop", r"(?<![A-Za-z0-9_])git (?:commit|push|log|rev-list)",
         r"(?<![A-Za-z0-9_])curl ", r"(?<![A-Za-z0-9_])ssh "),
    ),
    (
        "AI wording",
        (r"(?<![A-Za-z])AI(?![A-Za-z])", r"(?<![A-Za-z])LLM(?![A-Za-z])", r"Claude", r"Codex",
         r"(?<![A-Za-z])MCP(?![A-Za-z])", r"\bagent\b", r"model (answered|said)",
         r"fake (evidence|source) ID", r"evidence grade", r"evidence gate", r"Evidence ID"),
    ),
    (
        "operational vocabulary",
        (r"work log", r"learning note", r"lesson\s*\d+", r"rule promotion"),
    ),
    (
        "bypass description",
        (r"\bbypass\b", r"skip (the )?check", r"disable (the )?signature", r"\btamper\b", r"\bcheat\b"),
    ),
    (
        "history numbers",
        (r"\b\d+\s+commits?\b", r"\bcommit\s+#?\d+\b", r"\bcommit (title|hash)\b",
         r"(?<![0-9a-z])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{7,40}(?![0-9A-Za-z])"),
    ),
    ("error identifier", (r"EINVAL", r"TypeError", r"[A-Z][a-z]+Error(?![A-Za-z0-9_])")),
    ("configuration key", (r"Enable[A-Z]\w+",)),
    (
        "address",
        (r"(?<!\d)(?<!\d\.)\d{1,3}(?:\.\d{1,3}){3}(?!\d)(?!\.\d)", r"localhost", r"127\.0\.0\.1"),
    ),
    ("local path", (r"[A-Za-z]:\\", r"/home/", r"/Users/", r"Android/data")),
)
PUBLIC_ALLOWED = (r"room model", r"memory", r"Android \d+")
PUBLIC_RX = [(category, re.compile("|".join(f"(?:{p})" for p in patterns))) for category, patterns in PUBLIC_RULES]
MODE_PUBLIC_SKIP = {"file name or extension", "local path"}
ALLOW_RX = re.compile("|".join(f"(?:{p})" for p in PUBLIC_ALLOWED))
