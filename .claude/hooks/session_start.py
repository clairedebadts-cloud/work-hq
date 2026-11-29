"""SessionStart: every session opens with the team status and the check-in that is due."""

import subprocess
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]


def run(*args) -> str:
    r = subprocess.run([sys.executable, "orchestrator/hq.py", *args], cwd=WORK, capture_output=True, text=True)
    return (r.stdout or r.stderr).strip()


print("Team status (python3 orchestrator/hq.py status):")
print(run("status"))
print()
print(run("checkin"))
