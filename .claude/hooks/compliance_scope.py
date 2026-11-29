"""PreToolUse, compliance agent only: it reads its own folder and the drafts it checks,
nothing else. WebSearch only on the AI Act service desk, and only while
"adapting" is true in checks/compliance/config.json. The AI Act research skill
is the only skill that does not disallow WebSearch."""

import json
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
OWN = WORK / "checks" / "compliance"
AI_ACT_HOST = "ai-act-service-desk.ec.europa.eu"


def allowed_path(raw: str, cwd: str) -> bool:
    if not raw:
        return False
    p = Path(raw) if Path(raw).is_absolute() else Path(cwd or WORK) / raw
    p = p.resolve()
    if not p.is_relative_to(WORK) or "Private" in p.parts:
        return False
    return p.is_relative_to(OWN) or "drafts" in p.relative_to(WORK).parts


def deny(reason: str) -> int:
    print(f"compliance scope: {reason}", file=sys.stderr)
    return 2


def main() -> int:
    data = json.load(sys.stdin)
    if data.get("agent_type") != "compliance":
        return 0
    tool, inp, cwd = data.get("tool_name"), data.get("tool_input", {}), data.get("cwd", "")
    if tool == "WebSearch":
        cfg = json.loads((OWN / "config.json").read_text()) if (OWN / "config.json").exists() else {}
        if not cfg.get("ai_act", {}).get("adapting"):
            return deny("AI Act research is switched off (adapting: false). Check against regulations/ only.")
        if inp.get("allowed_domains") != [AI_ACT_HOST]:
            return deny(f'search only with allowed_domains: ["{AI_ACT_HOST}"] (https://{AI_ACT_HOST}/en).')
        return 0
    if tool in ("Read", "Grep", "Glob"):
        target = inp.get("file_path") or inp.get("path")
        if not allowed_path(target, cwd):
            return deny("read only checks/compliance/ (regulations, memory, config) and the draft under check. "
                        "Give that path explicitly.")
        return 0
    return deny(f"{tool} is not a compliance tool.")


if __name__ == "__main__":
    sys.exit(main())
