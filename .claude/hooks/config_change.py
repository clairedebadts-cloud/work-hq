"""ConfigChange and PostToolUse: note changed skills, rules, agents and settings for the
orchestrator in orchestrator/changes.md. Never blocks. hq.py's fingerprints then make
the next run of the affected agent or skill a 1:1."""

import json
import sys
from datetime import datetime
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
LOG = WORK / "orchestrator" / "changes.md"
WATCHED = ("/.claude/skills/", "/.claude/rules/", "/.claude/agents/", "/.claude/settings.json")


def main() -> int:
    data = json.load(sys.stdin)
    path = data.get("file_path") or data.get("tool_input", {}).get("file_path") or ""
    source = data.get("source") or data.get("tool_name") or "edit"
    full = Path(path).resolve().as_posix() if path else ""
    if not any(w in full for w in WATCHED):
        return 0
    try:
        rel = Path(full).relative_to(WORK).as_posix()
    except ValueError:
        rel = Path(full).name
    if not LOG.exists():
        LOG.write_text("# Changes to skills, rules, agents and settings\n\n"
                       "Noted by a hook. The next run of the affected agent or skill gets a 1:1.\n\n")
    with LOG.open("a") as fh:
        fh.write(f"- {datetime.now():%Y-%m-%d %H:%M} · {source} · {rel}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
