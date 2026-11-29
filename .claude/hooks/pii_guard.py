"""PreToolUse guard: no phone numbers, street addresses, email addresses or keys in Work.

Write and Edit: scans the new text. Bash: only for git commit, scans what the
commit would contain. Exit 2 blocks the call and tells Claude why.
"""

import json
import re
import subprocess
import sys

EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}\b")
EMAIL_OK = re.compile(r"(@example\.(com|org|net)|\.(example|test|invalid)|@anthropic\.com)$", re.I)  # reserved test domains, commit attribution
PHONE = re.compile(r"(?<![\w.:/-])(?:\+|00)[1-9][\d\s()./-]{7,18}\d|(?<![\w.:/-])0\d{2,4}[\s/-]\d{3,8}(?:[\s-]\d{2,6})?")
STREET = re.compile(
    r"\b\d{1,4}[a-z]?,?\s+(?:[A-Z][\w'-]+\s+){0,3}(?:Street|St\.|Road|Rd\.|Avenue|Ave\.|Lane|Boulevard|Blvd\.?)\b"
    r"|\b\d{1,4},?\s+(?:rue|avenue|boulevard|place|chemin|all[ée]e)\s+\w+"
    r"|\b[A-ZÄÖÜ][\wäöüß-]*(?:stra(?:ß|ss)e|str\.|weg|allee|platz|gasse|straat|laan|gracht)\s+\d{1,4}[a-z]?\b")
KEYS = [
    ("Anthropic API key", r"sk-ant-[\w-]{20,}"),
    ("API key", r"\bsk-[A-Za-z0-9]{32,}"),
    ("AWS key", r"\bAKIA[0-9A-Z]{16}\b"),
    ("GitHub token", r"\b(?:ghp|gho|ghs)_[A-Za-z0-9]{30,}|github_pat_\w{40,}"),
    ("Slack token", r"\bxox[abprs]-[\w-]{10,}"),
    ("Google API key", r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("Telegram bot token", r"\b\d{8,10}:AA[\w-]{30,}"),
    ("private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("secret in an assignment", r"(?i)\b(?:api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"\s]{16,}['\"]"),
]


def mask(s: str) -> str:
    s = s.strip()
    return s[:3] + "..." if len(s) > 6 else "..."


def findings(text: str) -> list:
    out = []
    for m in EMAIL.finditer(text):
        if not EMAIL_OK.search(m.group(0)):
            out.append(f"email address ({mask(m.group(0))})")
    for m in PHONE.finditer(text):
        if sum(c.isdigit() for c in m.group(0)) >= 8:
            out.append(f"phone number ({mask(m.group(0))})")
    for m in STREET.finditer(text):
        out.append(f"street address ({mask(m.group(0))})")
    for label, pat in KEYS:
        if re.search(pat, text):
            out.append(label)
    return out


def git(cwd: str, *args) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def commit_text(command: str, cwd: str) -> list:
    """(where, added text) for everything the commit could contain."""
    parts = [("staged changes", git(cwd, "diff", "--cached", "-U0"))]
    if re.search(r"\bgit\s+add\b|\s-[a-zA-Z]*a\b|--all\b", command):
        # Files may be staged in the same command: check tracked changes and new files too.
        parts.append(("changed files", git(cwd, "diff", "HEAD", "-U0")))
        for name in git(cwd, "ls-files", "--others", "--exclude-standard", "-z").split("\0"):
            if name:
                try:
                    with open(f"{cwd}/{name}", errors="ignore") as fh:
                        parts.append((name, fh.read(2_000_000)))
                except OSError:
                    pass
    out = []
    for where, text in parts:
        if where in ("staged changes", "changed files"):
            text = "\n".join(l[1:] for l in text.splitlines() if l.startswith("+") and not l.startswith("+++"))
        out.append((where, text))
    return out


def main() -> int:
    data = json.load(sys.stdin)
    tool, inp = data.get("tool_name"), data.get("tool_input", {})
    if tool == "Bash":
        command = inp.get("command", "")
        if not re.search(r"\bgit\b[^;&|]*\bcommit\b", command):
            return 0
        targets = commit_text(command, data.get("cwd") or ".")
    elif tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        text = inp.get("content") or inp.get("new_string") or inp.get("new_source") or ""
        text += "".join(e.get("new_string", "") for e in inp.get("edits", []))
        targets = [(inp.get("file_path") or inp.get("notebook_path") or "the file", text)]
    else:
        return 0
    problems = [(where, f) for where, text in targets for f in findings(text)]
    if not problems:
        return 0
    lines = [f"- {f} in {where}" for where, f in problems[:10]]
    print("Blocked by the house rules: nothing that identifies a person, and no keys, in Work files or commits.\n"
          + "\n".join(lines)
          + "\nRemove it or use a synthetic placeholder (IDs, @example.com). Do not work around this check.",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
