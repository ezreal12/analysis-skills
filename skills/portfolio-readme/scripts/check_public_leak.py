#!/usr/bin/env python3
"""Look for source-code leaks in files meant for a public showcase repo.

Usage:
  python check_public_leak.py --source <original clone> --target <path> [--target <path> ...]
                              [--deny denylist.txt] [--allow allowlist.txt]

Targets are files or folders: the showcase repo folder and the map sources in the
work folder (maps/). HTML is decoded first (JSON escapes, HTML entities, tags),
because the markmap HTML stores its text as entity-encoded JSON.

Errors (exit 1) - fix all of them before anything is pushed:
  copied-line    a source line of 20+ characters appears verbatim
  copied-run     12+ consecutive words appear in the same order as in a source file
  code-file      a source-code or config file is among the targets
  secret         a key, token or password-looking value
  internal-addr  a private IP address or an internal host name
  local-path     an absolute local path (C:\\Users\\..., /home/..., /Users/...)
  denied-term    a term from --deny
Warnings (exit 0) - review each one, then generalise it or keep it on purpose:
  file-name      a file name from the source (generic names like README.md are skipped)
  identifier     a class, function or type name defined in the source
  source-host    a host name that appears in a URL in the source
  email          an e-mail address

--allow lists exact strings to ignore, one per line, for findings that were reviewed
and accepted with the user. In both list files, lines starting with # are comments.
"""
import argparse
import html
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", "out", "target", ".venv", "venv",
             "__pycache__", ".idea", ".vscode", ".gradle", ".next", "coverage", ".mypy_cache"}
MAX_BYTES = 2_000_000
MIN_LINE = 20
RUN = 12
CODE_EXT = {
    ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".java", ".kt", ".kts", ".scala", ".go", ".rs",
    ".c", ".h", ".cpp", ".cc", ".hpp", ".cs", ".rb", ".php", ".swift", ".m", ".mm", ".dart", ".lua",
    ".pl", ".r", ".sql", ".sh", ".bash", ".ps1", ".bat", ".cmd", ".vue", ".svelte", ".gradle",
    ".groovy", ".tf", ".proto", ".ipynb", ".css", ".scss", ".less", ".yml", ".yaml", ".json",
    ".xml", ".properties", ".env", ".ini", ".toml", ".cfg", ".conf",
}
GENERIC_NAMES = {
    "readme.md", "license", "license.md", "license.txt", "package.json", "package-lock.json",
    "yarn.lock", "pnpm-lock.yaml", "requirements.txt", "pyproject.toml", "setup.py", "setup.cfg",
    "dockerfile", "makefile", ".gitignore", ".dockerignore", ".editorconfig", "index.js", "index.ts",
    "index.html", "main.py", "app.py", "main.go", "pom.xml", "build.gradle", "settings.gradle",
    "go.mod", "go.sum", "cargo.toml", "cargo.lock", "docker-compose.yml", "docker-compose.yaml",
    ".env.example", "tsconfig.json", "__init__.py", "changelog.md", "contributing.md",
}
COMMON_HOSTS = re.compile(
    r"(^|\.)(github\.com|githubusercontent\.com|github\.io|gitlab\.com|npmjs\.(com|org)|pypi\.org|"
    r"python\.org|mozilla\.org|w3\.org|google\.com|googleapis\.com|gstatic\.com|microsoft\.com|"
    r"apple\.com|amazon\.com|amazonaws\.com|docker\.(com|io)|maven\.org|apache\.org|jsdelivr\.net|"
    r"cloudflare\.com|unpkg\.com|openai\.com|anthropic\.com|wikipedia\.org|example\.(com|org)|"
    r"localhost|schema\.org|json-schema\.org|shields\.io)$",
    re.I,
)
SECRET = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    re.compile(r"(?i)\b(password|passwd|pwd|secret|api[_-]?key|access[_-]?key|auth[_-]?token)\b\s*[:=]\s*[\"']?[^\s\"'<>]{6,}"),
]
PRIVATE_IP = re.compile(
    r"\b(10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"
)
INTERNAL_HOST = re.compile(r"\b[a-z0-9-]+(\.[a-z0-9-]+)*\.(internal|corp|local|lan|intra|intranet)\b", re.I)
LOCAL_PATH = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\[^\s\"'<>|]+|(?<![A-Za-z])[A-Za-z]:/(?:Users|home|Documents)[^\s\"'<>|]*"
                        r"|(?<![\w.])/(?:Users|home)/[^/\s]+")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
URL_HOST = re.compile(r"https?://([A-Za-z0-9.-]+)")
DEFINED = re.compile(r"\b(?:class|interface|struct|enum|trait|def|func|function|fn|type|record|object)\s+([A-Za-z_][A-Za-z0-9_]{5,})")
WORD = re.compile(r"[0-9A-Za-z_]+|[가-힣]+")
MD_DECOR = re.compile(r"^[\s>*\-+#|]*(\d+[.)]\s*)?")
INLINE_CODE = re.compile(r"`([^`]+)`")


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def read_text(path):
    try:
        if path.stat().st_size > MAX_BYTES:
            return None
        data = path.read_bytes()
    except OSError:
        return None
    if b"\0" in data[:8192]:
        return None
    return data.decode("utf-8", errors="replace")


def walk(root):
    root = Path(root)
    if root.is_file():
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            yield Path(dirpath) / f


HANGUL = re.compile(r"[가-힣]")
CODEISH = re.compile(r"[{};=]|=>|\bfunction\b|\bvar\b|\bconst\b|\breturn\b")


def decode_html(text):
    """Text of a generated markmap page without the library boilerplate.

    The page embeds CSS and JavaScript of d3 and markmap. Those lines are generic and match web
    pages inside a source repository, which produced over a hundred false errors. The map content
    is checked from its Markdown source (--target maps/), so style blocks, library scripts and
    code-looking lines without Hangul are skipped here.
    """
    text = re.sub(r"<style\b.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<script\b[^>]*\bsrc=[^>]*>\s*</script>", " ", text, flags=re.S | re.I)
    text = text.replace("\\n", "\n").replace('\\"', '"').replace("\\/", "/")
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    keep = [ln for ln in text.splitlines() if HANGUL.search(ln) or not CODEISH.search(ln)]
    return "\n".join(keep)


def read_list(path):
    if not path:
        return []
    return [ln.strip() for ln in Path(path).read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", required=True)
    ap.add_argument("--target", action="append", required=True)
    ap.add_argument("--deny")
    ap.add_argument("--allow")
    a = ap.parse_args()

    src_root = Path(a.source).resolve()
    deny = read_list(a.deny)
    allow = read_list(a.allow)

    # ---- index the source
    lines, runs, names, idents, hosts = {}, {}, set(), set(), set()
    skipped = 0
    n_files = 0
    for p in walk(src_root):
        text = read_text(p)
        if text is None:
            skipped += 1
            continue
        n_files += 1
        rel = p.relative_to(src_root).as_posix()
        if p.name.lower() not in GENERIC_NAMES and len(p.name) >= 5:
            names.add(p.name)
        for i, ln in enumerate(text.splitlines(), 1):
            n = norm(ln)
            if len(n) >= MIN_LINE and re.search(r"[0-9A-Za-z가-힣]", n):
                lines.setdefault(n, f"{rel}:{i}")
        words = [w.lower() for w in WORD.findall(text)]
        for i in range(len(words) - RUN + 1):
            runs.setdefault(hash(tuple(words[i:i + RUN])), rel)
        idents.update(DEFINED.findall(text))
        for h in URL_HOST.findall(text):
            h = h.lower().rstrip(".")
            if "." in h and not COMMON_HOSTS.search(h):
                hosts.add(h)
    if n_files == 0:
        sys.exit(f"no readable text files under --source {src_root}. Wrong path?")

    findings = []

    def add(level, kind, where, text):
        if any(s in text for s in allow):
            return
        findings.append((level, kind, where, text.strip()[:160]))

    # ---- scan targets
    n_targets = 0
    for t in a.target:
        tpath = Path(t).resolve()
        if not tpath.exists():
            sys.exit(f"--target does not exist: {t}")
        for p in walk(tpath):
            try:
                p.resolve().relative_to(src_root)
                continue  # never scan the source against itself
            except ValueError:
                pass
            rel = (Path(tpath.name) / p.relative_to(tpath)).as_posix() if tpath.is_dir() else p.name
            if p.suffix.lower() in CODE_EXT:
                add("ERROR", "code-file", rel, p.name)
            text = read_text(p)
            if text is None:
                continue
            n_targets += 1
            if p.suffix.lower() in (".html", ".htm"):
                text = decode_html(text)
            tlines = text.splitlines()

            # verbatim lines: whole line without markdown decoration, inline code spans, table cells
            for i, ln in enumerate(tlines, 1):
                cands = {norm(MD_DECOR.sub("", ln)), norm(ln)}
                cands.update(norm(c) for c in INLINE_CODE.findall(ln))
                if "|" in ln:
                    cands.update(norm(c) for c in ln.split("|"))
                for c in cands:
                    if len(c) >= MIN_LINE and c in lines:
                        add("ERROR", "copied-line", f"{rel}:{i}", f"{c}  (source {lines[c]})")
                        break

            # consecutive word runs
            seq = []
            for i, ln in enumerate(tlines, 1):
                seq.extend((w.lower(), i) for w in WORD.findall(ln))
            reported = set()
            for k in range(len(seq) - RUN + 1):
                h = hash(tuple(w for w, _ in seq[k:k + RUN]))
                if h in runs:
                    line_no = seq[k][1]
                    if line_no not in reported:
                        reported.add(line_no)
                        snippet = " ".join(w for w, _ in seq[k:k + RUN])
                        add("ERROR", "copied-run", f"{rel}:{line_no}", f"{snippet}  (source {runs[h]})")

            for i, ln in enumerate(tlines, 1):
                where = f"{rel}:{i}"
                for rx in SECRET:
                    m = rx.search(ln)
                    if m:
                        add("ERROR", "secret", where, m.group(0))
                for rx in (PRIVATE_IP, INTERNAL_HOST):
                    m = rx.search(ln)
                    if m:
                        add("ERROR", "internal-addr", where, m.group(0))
                m = LOCAL_PATH.search(ln)
                if m:
                    add("ERROR", "local-path", where, m.group(0))
                low = ln.lower()
                for term in deny:
                    if term.lower() in low:
                        add("ERROR", "denied-term", where, term)
                for nm in names:
                    if nm in ln:
                        add("WARN", "file-name", where, nm)
                words = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]{5,}", ln))
                for idt in words & idents:
                    add("WARN", "identifier", where, idt)
                for h in URL_HOST.findall(ln):
                    if h.lower().rstrip(".") in hosts:
                        add("WARN", "source-host", where, h)
                for m in EMAIL.finditer(ln):
                    add("WARN", "email", where, m.group(0))

    if n_targets == 0:
        sys.exit("no readable text files among --target. Wrong path?")

    errors = [f for f in findings if f[0] == "ERROR"]
    warns = [f for f in findings if f[0] == "WARN"]
    sys.stdout.reconfigure(encoding="utf-8")
    for level, kind, where, text in errors:
        print(f"{level:5} {kind:13} {where}  {text}")
    # warnings repeat (one name on many lines): group by kind, file and text
    grouped = {}
    for _, kind, where, text in warns:
        grouped.setdefault((kind, where.rsplit(":", 1)[0], text), []).append(where.rsplit(":", 1)[1])
    for (kind, path, text), nums in grouped.items():
        more = f" (+{len(nums) - 1} more lines)" if len(nums) > 1 else ""
        print(f"WARN  {kind:13} {path}:{nums[0]}{more}  {text}")
    print(f"\nsource: {n_files} text files indexed ({skipped} skipped: binary or over {MAX_BYTES} bytes)")
    print(f"targets: {n_targets} text files scanned")
    print(f"Summary: {len(errors)} error(s), {len(warns)} warning(s) in {len(grouped)} group(s)")
    print("OK: no errors." if not errors else "FAIL: fix every ERROR before pushing.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
