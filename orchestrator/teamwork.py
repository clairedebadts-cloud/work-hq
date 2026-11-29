"""Team rules for the orchestrator: review hand-over, check-ins, checks, capacity, routing.

Plain Python, no model calls. hq.py wires these into commands; selftest.py tests them.
"""

import csv
import hashlib
import json
import re
from datetime import date, timedelta
from fnmatch import fnmatch
from pathlib import Path

# ------------------------------------------------------------ review hand-over


def record_grade(pf, mine, blind, handover_after: int) -> str:
    """Compare my grade with the blind grader's. Returns what changed.

    I review an agent until the blind grader has matched me `handover_after`
    times in a row. Then the orchestrator takes over clear yes/no checks. Any
    disagreement hands review back to me and starts the count again. The model
    never rates its own confidence: only this count decides.
    """
    if mine is None:
        if pf.reviewer != "orchestrator":
            raise ValueError("I still review this agent: give my grade (--mine) as well.")
        return "graded by the orchestrator (clear yes/no checks only)"
    if blind is None:
        return "graded by me"
    if mine == blind:
        pf.agreement_streak += 1
        if pf.reviewer != "orchestrator" and pf.agreement_streak >= handover_after:
            pf.reviewer = "orchestrator"
            return (f"blind grade matched mine {pf.agreement_streak} times in a row: "
                    "the orchestrator now reviews clear yes/no checks. Judgement calls stay with me")
        return f"blind grade matched mine ({pf.agreement_streak} of {handover_after} in a row)"
    was = pf.reviewer
    pf.agreement_streak = 0
    pf.reviewer = "me"
    return ("disagreement: review is back with me, count starts again"
            if was == "orchestrator" else "disagreement: count starts again")

# ------------------------------------------------------------ check-in cadence

CADENCE = {"daily": 1, "weekly": 7, "monthly": 30}


def cadence(pfs: list) -> str:
    """Daily while anyone is onboarding (or supervised), weekly while anyone is developing."""
    if not pfs or any(pf.level == 0 or pf.supervised for pf in pfs):
        return "daily"
    if any(pf.level == 1 for pf in pfs):
        return "weekly"
    return "monthly"


def checkin_due(last: str | None, how: str, today: date) -> bool:
    return last is None or (today - date.fromisoformat(last)).days >= CADENCE[how]

# ------------------------------------------------------------ check records


def file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def load_checks(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {}


def record_check(checks: dict, rel: str, by: str, verdict: str, digest: str, today: str, note: str = "") -> None:
    checks.setdefault(rel, {})[by] = {"verdict": verdict, "digest": digest, "date": today, "note": note}


def drafts_needing_checks(work: Path, patterns: list, required: list, checks: dict) -> list:
    """Drafts with a missing or stale (draft changed since) required check."""
    out = []
    for path in sorted(work.rglob("drafts/**/*")):
        if not path.is_file():
            continue
        rel = path.relative_to(work).as_posix()
        if "/tests/" in f"/{rel}" or path.name in ("README.md", ".gitkeep"):
            continue
        if not any(fnmatch(rel, p) for p in patterns):
            continue
        digest = file_digest(path)
        done = checks.get(rel, {})
        missing = [by for by in required if done.get(by, {}).get("digest") != digest]
        if missing:
            out.append((rel, missing))
    return out

# ------------------------------------------------------------ test capacity


def capacity(calendar: Path, cfg: dict, today: date) -> dict:
    """Tests running or planned in the next two weeks, against the limits in config."""
    rows = list(csv.DictReader(calendar.open())) if calendar.exists() else []
    horizon = today + timedelta(days=14)
    active = [r for r in rows if r["status"] in ("running", "planned")
              and date.fromisoformat(r["start_date"]) <= horizon
              and date.fromisoformat(r["end_date"]) >= today]
    tokens = len(active) * cfg["tokens_per_test"]
    room = len(active) < cfg["max_parallel"] and tokens + cfg["tokens_per_test"] <= cfg["token_budget"]
    return {"active": [r["test_id"] for r in active], "max": cfg["max_parallel"],
            "tokens": tokens, "budget": cfg["token_budget"], "room": room}

# ------------------------------------------------------------ routing


def route(request: str, routes: list, drafts: set) -> dict:
    """Pick the route whose keywords match most often. Ties go to the first route."""
    text = request.lower()
    best, best_hits = None, 0
    for r in routes:
        hits = sum(1 for k in r["keywords"] if re.search(rf"\b{re.escape(k)}\b", text))
        if hits > best_hits:
            best, best_hits = r, hits
    if best is None:
        return {"name": "unclear", "chain": ["me"], "note": "No route matches: ask me who should take it."}
    chain = list(best["chain"])
    for agent, words in best.get("extras", {}).items():
        if any(re.search(rf"\b{re.escape(w)}\b", text) for w in words):
            chain.insert(best.get("extras_at", 1), agent)
    held = [a for a in chain if a in drafts]
    note = (f"Draft roles, not confirmed yet: {', '.join(held)}. Ask me before routing to them."
            if held else best.get("note", ""))
    return {"name": best["name"], "chain": chain, "note": note}
