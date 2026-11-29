"""Stop hook: the orchestrator cannot finish while a customer-facing draft has no
compliance and brand check recorded (python3 orchestrator/hq.py check ...)."""

import json
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WORK / "orchestrator"))
import teamwork  # noqa: E402

CONFIG = json.loads((WORK / "orchestrator" / "config.json").read_text())


def main() -> int:
    sys.stdin.read()
    todo = teamwork.drafts_needing_checks(WORK, CONFIG["checks"]["drafts"], CONFIG["checks"]["required"],
                                          teamwork.load_checks(WORK / "orchestrator" / "checks.json"))
    if not todo:
        return 0
    lines = "\n".join(f"- {rel}: no {' or '.join(missing)} check" for rel, missing in todo)
    print("Not finished. These drafts have no current check recorded:\n" + lines +
          "\nRun the compliance and brand agents on each, record each verdict with "
          "`python3 orchestrator/hq.py check <draft> --by <agent> --verdict ready|flag|block`, then finish. "
          "A draft that changed after its check needs a new check.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
