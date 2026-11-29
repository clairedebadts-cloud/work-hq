"""The doorbell: decides which alerts reach me, and in what words.

No network and no secrets. A message is a fixed template filled with a kind, a
skill and a path inside Work. It never carries draft text, numbers, names or
data. An alert that passes the checks is "ready": in a Claude Code session
started with the Telegram channel, Claude relays that exact message to me
there. Outside such a session it is only logged in notifications.md.
"""

from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
LOG = HERE / "notifications.md"

TEMPLATES = {
    "block": "BLOCK on {skill}: output held. Reply here or open Claude Code: {path}",
    "approval_waiting": "Approval waiting on {skill}. Sends are approved at the laptop: {path}",
    "review_due": "1:1 due for {skill}. Reply here or open Claude Code: {path}",
    "weekly_report": "Weekly orchestrator report ready. Reply here or open Claude Code: {path}",
    "model_down": "Model {skill} is not working. Jobs on it are on hold until you pick a replacement. Reply here or open Claude Code: {path}",
    "checkin_due": "Team check-in due ({skill}). Reply here or open Claude Code: {path}",
    "skill_gap": "Skill gap on {skill}: it had to ask something not written down. Reply here or open Claude Code: {path}",
    "data_alert": "Data alert from {skill}. Reply here or open Claude Code: {path}",
    "test_capacity": "A new test needs your OK on capacity and token budget ({skill}). Reply here or open Claude Code: {path}",
    "doc_missing": "A company document is missing for {skill}. Reply here or open Claude Code: {path}",
}
NEVER_HELD = {"block", "model_down", "data_alert"}  # these go through even over the daily cap
NEVER_SKIPPED = {"block"}             # a BLOCK is relayed every time, even twice a day


def _safe_path(path: str) -> str:
    """A relative path that exists inside Work, outside Private/ and .env files."""
    target = (WORK / path).resolve()
    if not target.is_relative_to(WORK):
        raise ValueError(f"path is outside Work: {path}")
    rel = target.relative_to(WORK)
    if "Private" in rel.parts or rel.name.startswith(".env"):
        raise ValueError(f"path is not allowed: {path}")
    if not target.exists():
        raise ValueError(f"path does not exist: {path}")
    return rel.as_posix()


def _log_lines() -> list[str]:
    return LOG.read_text().splitlines() if LOG.exists() else []


def _write_log(stamp: str, kind: str, skill: str, path: str, status: str) -> None:
    if not LOG.exists():
        LOG.write_text("# Notifications\n\nEvery alert the orchestrator raised, relayed or not.\n\n")
    with LOG.open("a") as fh:
        fh.write(f"- {stamp} | {kind} | {skill} | {path} | {status}\n")


def notify(kind: str, skill: str, path: str, config: dict) -> tuple[str, str]:
    """Raise one alert. Returns (status, message). Status "ready" means relay it."""
    if kind not in TEMPLATES:
        raise ValueError(f"unknown kind '{kind}'. Known: {', '.join(TEMPLATES)}")
    path = _safe_path(path)
    message = TEMPLATES[kind].format(skill=skill, path=path)

    now = datetime.now()
    stamp = now.strftime("%Y-%m-%d %H:%M")
    today = now.strftime("%Y-%m-%d")
    lines = [l for l in _log_lines() if l.startswith(f"- {today}")]

    # The same alert goes out once a day. A BLOCK is never skipped.
    key = f"| {kind} | {skill} | {path} |"
    if kind not in NEVER_SKIPPED and any(key in l and l.endswith("| ready") for l in lines):
        return "duplicate today, not relayed again", message

    ready_today = sum(1 for l in lines if l.endswith("| ready"))
    if not config.get("notify", True):
        status = "off (notify is false in config.json)"
    elif kind not in NEVER_HELD and ready_today >= config.get("notify_daily_cap", 10):
        status = "held (daily cap reached)"
    else:
        status = "ready"
    _write_log(stamp, kind, skill, path, status)
    return status, message
