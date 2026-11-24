#!/usr/bin/env python3
"""
secret-scan.py: keep credentials and private details out of this public repo.

Modes:
  python3 ops/secret-scan.py --staged    lines being added by the next commit (pre-commit hook)
  python3 ops/secret-scan.py --all       every tracked file at HEAD
  python3 ops/secret-scan.py --history   every line ever added on any branch (slow)

Exit 0 = clean. Exit 1 = something matched. Exit 2 = the scan could not run. Matches are reported by file and
rule name only. The matching text is never printed.

Python standard library only.
"""
import re
import subprocess
import sys
from pathlib import Path

# rule name -> pattern. Applied to every scanned line.
BLOCK = {
    "GitHub token": r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}",
    "Netlify token": r"\bnfp_[A-Za-z0-9]{20,}",
    "Anthropic key": r"\bsk-ant-[A-Za-z0-9_-]{20,}",
    "OpenAI-style key": r"\bsk-[A-Za-z0-9]{32,}",
    "Telegram bot token": r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b",
    "Telegram chat ID": r"(?<![\w.-])-(?:100)?\d{10}(?![\w.-])",
    "AWS access key": r"\bAKIA[0-9A-Z]{16}\b",
    "Private key block": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "Password assignment": r"(?i)\b(password|passwd|secret|api[_-]?key|auth[_-]?token)\b\s*[:=]\s*['\"][^'\"\s]{6,}['\"]",
    "Credential in URL": r"https?://[^/\s:@]+:[^/\s:@]+@",
    "Path into a secrets folder": r"\.openclaw/secrets|/secrets/[A-Za-z0-9._-]+\.(env|txt|json)",
    "Netlify site ID": r"--site[= ][0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
}

# Personal contact details. Allowed only on the public contact pages.
CONTACT = {
    "Email address": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}",
    "Phone number": r"(?<!\d)\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)",
}
CONTACT_ALLOWED_PATHS = ("src/pages/Coaches.jsx", "src/pages/SupportTeam.jsx", "src/pages/TeamInfo.jsx")
CONTACT_ALLOWED_TEXT = ("noreply@anthropic.com", "@edinaboysgolf.com", "@2x", "@vitejs", "@types")

SKIP_PATHS = ("package-lock.json", "ops/secret-scan.py")
SKIP_SUFFIXES = (".webp", ".png", ".jpg", ".jpeg", ".svg", ".ico", ".pdf", ".xlsx", ".gz", ".eszip", ".lock")

BLOCK_RE = {k: re.compile(v) for k, v in BLOCK.items()}
CONTACT_RE = {k: re.compile(v) for k, v in CONTACT.items()}


REPO = Path(__file__).resolve().parents[1]


def git(*args):
    """Run git in this repo. A git failure is an error, never a clean result."""
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        print(f"secret-scan: git {args[0]} failed: {r.stderr.strip()[:200]}", file=sys.stderr)
        sys.exit(2)
    return r.stdout


def skip(path):
    return path in SKIP_PATHS or path.endswith(SKIP_SUFFIXES)


def check_line(path, line, hits):
    for name, rx in BLOCK_RE.items():
        if rx.search(line):
            hits.add((path, name))
    if path not in CONTACT_ALLOWED_PATHS:
        cleaned = line
        for ok in CONTACT_ALLOWED_TEXT:
            cleaned = cleaned.replace(ok, "")
        for name, rx in CONTACT_RE.items():
            if rx.search(cleaned):
                hits.add((path, name))


def scan_diff(diff_text, hits):
    """Scan added lines of a unified diff."""
    path = None
    for line in diff_text.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
            continue
        if path is None or skip(path):
            continue
        if line.startswith("+") and not line.startswith("+++"):
            check_line(path, line[1:], hits)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--staged"
    hits = set()
    if mode == "--staged":
        scan_diff(git("diff", "--cached", "--unified=0", "--no-color"), hits)
        names = git("diff", "--cached", "--name-only", "--diff-filter=A").split("\n")
        for n in names:
            if n.endswith(".env") or "/secrets/" in n:
                hits.add((n, "Credential file added"))
    elif mode == "--all":
        for path in git("ls-files").split("\n"):
            if not path or skip(path):
                continue
            for line in git("show", f"HEAD:{path}").splitlines():
                check_line(path, line, hits)
    elif mode == "--history":
        scan_diff(git("log", "--all", "-p", "--unified=0", "--no-color", "--format="), hits)
    else:
        print(__doc__)
        return 2

    if hits:
        print(f"secret-scan {mode}: {len(hits)} finding(s). Matching text is not shown.")
        for path, name in sorted(hits):
            print(f"  {path}: {name}")
        return 1
    print(f"secret-scan {mode}: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
