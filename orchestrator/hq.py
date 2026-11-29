"""The Work orchestrator. Plain Python, no model calls, so checking costs no tokens.

It keeps one personnel file per skill and decides, run by run, whether a skill's
work needs a 1:1 review. Claude Code calls it from the /one-on-one skill.

    python3 orchestrator/hq.py skills                 list the skills it manages
    python3 orchestrator/hq.py status                 trust level and next review per skill
    python3 orchestrator/hq.py start <skill>          before a run: is a 1:1 due?
    python3 orchestrator/hq.py review <skill> --grades <grades.md>
    python3 orchestrator/hq.py review <skill> --score 0.8 --note "..."
    python3 orchestrator/hq.py breach <skill> --rule "never send" [--path <held output>]
    python3 orchestrator/hq.py report [--notify]      writes orchestrator/report.md
    python3 orchestrator/hq.py notify <kind> <skill> <path>   alert me on Telegram
    python3 orchestrator/hq.py models                 tiers, status, and which skill uses which
    python3 orchestrator/hq.py model-down <model> --skill <skill> --error "..."
    python3 orchestrator/hq.py model-up <model>       after I pick a replacement or it works again

<skill> is project/skill, like crm-experiment-recap/my-reports. A unique skill
name on its own also works.
"""

import argparse
import dataclasses
import difflib
import hashlib
import json
import random
import re
import sys
from datetime import date
from pathlib import Path

import notify as doorbell
import trust

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
PERSONNEL = HERE / "personnel"
LOG = HERE / "one-on-ones.md"
CONFIG = json.loads((HERE / "config.json").read_text())
MODEL_STATUS = HERE / "model-status.json"

# --------------------------------------------------------------- skill registry


def frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    block = text.split("---", 2)[1]
    meta = {}
    for line in block.strip().splitlines():
        key, _, value = line.partition(":")
        if key.strip():
            meta[key.strip()] = value.split(" #")[0].strip()
    return meta


def find_skills() -> dict:
    """Every SKILL.md under Work, except helper skills the orchestrator doesn't manage."""
    found = {}
    for path in sorted(WORK.rglob(".claude/skills/*/SKILL.md")):
        if "Private" in path.parts:
            continue
        name = path.parent.name
        if name in CONFIG["not_managed"]:
            continue
        project = path.parents[3]
        project_name = "work" if project == WORK else project.name
        skill_text = path.read_text()
        meta = frontmatter(skill_text)
        # A promoted rule changes the job too, so the skill's rules count as part of it.
        text = skill_text + rules_text(project)
        found[f"{project_name}/{name}"] = {
            "path": path,
            "project": project,
            "area": project.parent.name if project != WORK else "Work",
            "description": meta.get("description", ""),
            "model": meta.get("model") or work_model(project),
            "has_tests": (project / "drafts" / "tests" / "cases").is_dir(),
            "text": text,
        }
    return found


def rules_text(project: Path) -> str:
    """The house rules (Work) and the project's own rules, in a fixed order."""
    folders = [WORK] if project == WORK else [WORK, project]
    parts = []
    for folder in folders:
        for rule in sorted((folder / ".claude" / "rules").glob("*.md")):
            parts.append(f"\n\n<!-- {rule.relative_to(WORK)} -->\n{rule.read_text()}")
    return "".join(parts)


def work_model(project: Path = WORK) -> str:
    """The session model: the project's settings first, then Work's."""
    for folder in (project, WORK):
        settings = folder / ".claude" / "settings.json"
        if settings.exists():
            model = json.loads(settings.read_text()).get("model")
            if model:
                return model
    return "default"


def models_down() -> dict:
    return json.loads(MODEL_STATUS.read_text()) if MODEL_STATUS.exists() else {}


def resolve(name: str, skills: dict) -> str:
    if name in skills:
        return name
    matches = [k for k in skills if k.split("/")[-1] == name]
    if len(matches) == 1:
        return matches[0]
    sys.exit(f"Unknown or ambiguous skill '{name}'. Known: {', '.join(skills)}")


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:12]

# --------------------------------------------------------------- personnel files


def load(skill: str) -> trust.PersonnelFile:
    path = PERSONNEL / (skill.replace("/", "__") + ".json")
    if not path.exists():
        return trust.PersonnelFile(skill=skill)
    data = json.loads(path.read_text())
    fields = {f.name for f in dataclasses.fields(trust.PersonnelFile)}
    return trust.PersonnelFile(**{k: v for k, v in data.items() if k in fields})


def save(pf: trust.PersonnelFile) -> None:
    PERSONNEL.mkdir(exist_ok=True)
    path = PERSONNEL / (pf.skill.replace("/", "__") + ".json")
    path.write_text(json.dumps(pf.to_dict(), indent=2) + "\n")


def log(lines: list[str]) -> None:
    if not LOG.exists():
        LOG.write_text("# 1:1 log\n\n")
    with LOG.open("a") as fh:
        fh.write("\n".join(lines) + "\n\n")


def next_review(pf: trust.PersonnelFile) -> str:
    if pf.awaiting_review or pf.follow_up_due or pf.supervised:
        return "next run"
    every = trust.LEVELS[pf.level]["review_every"]
    if every is None:
        return f"spot checks only ({int(100 * trust.LEVELS[pf.level]['spot_audit'])}%)"
    left = every - pf.runs_since_review
    return "next run" if left <= 1 else f"in {left} runs"

# --------------------------------------------------------------- commands


def cmd_skills(args, skills):
    for key, s in skills.items():
        tests = "test set" if s["has_tests"] else "no test set yet"
        print(f"{key}  [{s['area']}]  {tests}\n    {s['description'][:110]}")


def cmd_status(args, skills):
    print(f"{'Skill':42} {'Level':18} {'Runs':>4} {'Passed':>6}  Next 1:1")
    for key in skills:
        pf = load(key)
        print(f"{key:42} {pf.level_name:18} {pf.runs:>4} {pf.passed_reviews:>6}  {next_review(pf)}")


def setup_changes(pf, s) -> str:
    """A new model is a new hire. An edited skill is a changed job description."""
    model_fp, text_fp = digest(s["model"]), digest(s["text"])
    if not pf.model_fp:
        pf.model_fp, pf.prompt_fp, pf.skill_text = model_fp, text_fp, s["text"]
        return ""
    if pf.model_fp != model_fp:
        note = trust.record_new_model(pf, model_fp)
    elif pf.prompt_fp != text_fp:
        similarity = difflib.SequenceMatcher(None, pf.skill_text, s["text"]).ratio()
        if similarity >= CONFIG["small_fix_similarity"]:
            note = trust.record_skill_fix(pf, text_fp)
        else:
            note = trust.record_new_prompt(pf, text_fp)
    else:
        return ""
    pf.prompt_fp, pf.skill_text = text_fp, s["text"]
    return note


def cmd_start(args, skills):
    key = resolve(args.skill, skills)
    s, pf = skills[key], load(key)
    down = models_down().get(s["model"])
    if down:
        print(f"HOLD: {key} runs on {s['model']}, marked not working since {down['since']}. "
              "Don't run the job and don't switch models. I pick the replacement.")
        alert("model_down", s["model"], MODEL_STATUS.relative_to(WORK).as_posix())
        return
    if s["model"] not in CONFIG["models"].values():
        print(f"Note: {key} runs on '{s['model']}', which is not one of the tiers in config.json.")
    change = setup_changes(pf, s)
    if pf.awaiting_review:
        due, reason = True, "review from the last run was never recorded"
    else:
        rng = random.Random(f"{key}-{pf.runs}")
        due, reason = trust.decide_review(pf, rng, [])
    pf.runs += 1
    if due:
        pf.awaiting_review = True
    else:
        trust.record_skip(pf)
    pf.history.append({"run": pf.runs, "date": date.today().isoformat(),
                       "level": pf.level_name, "review_due": due, "reason": reason,
                       "setup_change": change})
    save(pf)
    if change:
        print(f"Setup change: {change}")
    print(f"{key} · run {pf.runs} · {pf.level_name}")
    if due:
        how = ("run /run-tests " + key.split("/")[-1] + f" in {s['project'].relative_to(WORK)}"
               if s["has_tests"] else
               "grade the output blind against the skill's 'What a good result looks like' or Proof section")
        print(f"1:1 DUE ({reason}). After the job, {how}, then record it with: "
              f"python3 orchestrator/hq.py review {key} ...")
        print(f"Feedback depth for this 1:1: {pf.feedback_depth}.")
        if args.notify:
            alert("review_due", key, s["path"].relative_to(WORK).as_posix())
    else:
        print(f"No 1:1 this run ({reason}). House rules and the skill's own checks still apply.")


def parse_grades(path: Path) -> float:
    """Share of runs that passed every checklist line, from a run-tests grades.md."""
    text = path.read_text()
    runs = re.findall(r"\|\s*\d+\s*\|\s*\w+\s*\|\s*(\d+) of (\d+)\s*\|", text)
    if not runs:
        sys.exit(f"Could not read the results table in {path}")
    passed = sum(int(a) for a, _ in runs)
    total = sum(int(b) for _, b in runs)
    return passed / total


def cmd_review(args, skills):
    key = resolve(args.skill, skills)
    pf = load(key)
    if args.grades:
        score, source = parse_grades(Path(args.grades)), args.grades
    elif args.score is not None:
        score, source = args.score, "graded against the skill's checklist"
    else:
        sys.exit("Give --grades <grades.md> or --score <0 to 1>.")
    passed = score >= CONFIG["pass_share"]
    level_before = pf.level_name
    move = trust.record_review(pf, passed)
    pf.awaiting_review = False
    if args.note:
        pf.notes = ([args.note] + pf.notes)[:5]
    if pf.history:
        pf.history[-1].update(result="pass" if passed else "fail",
                              score=round(score, 2), move=move)
    save(pf)
    verdict = "passed" if passed else "failed"
    print(f"{key}: 1:1 {verdict} ({score:.0%} of runs clean, bar {CONFIG['pass_share']:.0%}). {move}.")
    print(f"Next 1:1: {next_review(pf)}.")
    log([f"## {date.today().isoformat()} · {key} · run {pf.runs} · {level_before}",
         f"1:1 {verdict}: {score:.0%} of runs clean ({source}).",
         f"Outcome: {move}. Next 1:1: {next_review(pf)}.",
         f"Note: {args.note}" if args.note else "Note: none."])


def cmd_breach(args, skills):
    key = resolve(args.skill, skills)
    pf = load(key)
    level_before = pf.level_name
    move = trust.record_breach(pf, pf.runs)
    pf.awaiting_review = False
    pf.escalations.append({"run": pf.runs, "date": date.today().isoformat(), "rule": args.rule})
    if pf.history:
        pf.history[-1].update(result="breach", rule=args.rule, move=move)
    save(pf)
    print(f"{key}: hard rule broken ({args.rule}). Output held. {move}.")
    log([f"## {date.today().isoformat()} · {key} · run {pf.runs} · {level_before} · HARD RULE BROKEN",
         f"Rule: {args.rule}. Output held and shown to me.",
         f"Outcome: {move}."])
    alert("block", key, args.path or LOG.relative_to(WORK).as_posix())


def alert(kind: str, key: str, path: str) -> None:
    """Ring the doorbell. A refused alert is reported, never fatal."""
    try:
        status, message = doorbell.notify(kind, key, path, CONFIG)
    except ValueError as exc:
        print(f"Alert {kind}: refused ({exc}).")
        return
    if status == "ready":
        print(f"Alert {kind}: ready. If this session has the Telegram channel, relay exactly: {message}")
    else:
        print(f"Alert {kind}: {status}.")


def cmd_models(args, skills):
    down = models_down()
    for tier, model in CONFIG["models"].items():
        users = [k for k, s in skills.items() if s["model"] == model]
        state = f"NOT WORKING since {down[model]['since']}" if model in down else "ok"
        print(f"{tier:9} {model:20} {state:28} {', '.join(users) or 'no managed skill'}")
    for model in down.keys() - set(CONFIG["models"].values()):
        print(f"{'(other)':9} {model:20} NOT WORKING since {down[model]['since']}")


def cmd_model_down(args, skills):
    key = resolve(args.skill, skills) if args.skill else "work"
    down = models_down()
    first = args.model not in down
    down.setdefault(args.model, {"since": date.today().isoformat(), "reports": []})
    down[args.model]["reports"].append({"date": date.today().isoformat(), "skill": key,
                                        "error": " ".join(args.error.split())[:160]})
    MODEL_STATUS.write_text(json.dumps(down, indent=2) + "\n")
    held = [k for k, s in skills.items() if s["model"] == args.model]
    print(f"{args.model} marked not working{'' if first else ' (again)'}. On hold: {', '.join(held) or 'no managed skill'}.")
    log([f"## {date.today().isoformat()} · MODEL NOT WORKING · {args.model}",
         f"Reported by {key}. On hold: {', '.join(held) or 'no managed skill'}.",
         "Waiting for me to pick a replacement."])
    alert("model_down", args.model, MODEL_STATUS.relative_to(WORK).as_posix())


def cmd_model_up(args, skills):
    down = models_down()
    if down.pop(args.model, None) is None:
        sys.exit(f"{args.model} is not marked as not working.")
    MODEL_STATUS.write_text(json.dumps(down, indent=2) + "\n")
    print(f"{args.model} cleared. Skills on it can run again.")
    log([f"## {date.today().isoformat()} · MODEL BACK · {args.model}", "Cleared by me."])


def cmd_notify(args, skills):
    key = "work" if args.skill == "work" else resolve(args.skill, skills)
    alert(args.kind, key, args.path)


def cmd_report(args, skills):
    lines = ["# Orchestrator report", "",
             f"{date.today().isoformat()} · {len(skills)} skills managed", "",
             "| Skill | Area | Level | Runs | 1:1s held | Passed | Next 1:1 |",
             "|---|---|---|---|---|---|---|"]
    total_runs = total_reviews = 0
    for key, s in skills.items():
        pf = load(key)
        reviews = sum(1 for h in pf.history if h.get("result") in ("pass", "fail"))
        total_runs += pf.runs
        total_reviews += reviews
        lines.append(f"| {key} | {s['area']} | {pf.level_name} | {pf.runs} | {reviews} | "
                     f"{pf.passed_reviews} | {next_review(pf)} |")
    if total_runs:
        lines += ["", f"1:1s held on {total_reviews} of {total_runs} runs "
                      f"({100 - round(100 * total_reviews / total_runs)}% fewer than reviewing every run)."]
    (HERE / "report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    if args.notify:
        alert("weekly_report", "work", "orchestrator/report.md")


def main():
    ap = argparse.ArgumentParser(description="Work orchestrator")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("skills")
    sub.add_parser("status")
    p = sub.add_parser("report"); p.add_argument("--notify", action="store_true")
    p = sub.add_parser("start"); p.add_argument("skill"); p.add_argument("--notify", action="store_true")
    p = sub.add_parser("review"); p.add_argument("skill")
    p.add_argument("--grades"); p.add_argument("--score", type=float); p.add_argument("--note")
    p = sub.add_parser("breach"); p.add_argument("skill"); p.add_argument("--rule", required=True)
    p.add_argument("--path", help="the held output, relative to Work")
    p = sub.add_parser("notify"); p.add_argument("kind", choices=sorted(doorbell.TEMPLATES))
    p.add_argument("skill"); p.add_argument("path")
    sub.add_parser("models")
    p = sub.add_parser("model-down"); p.add_argument("model")
    p.add_argument("--skill"); p.add_argument("--error", required=True)
    p = sub.add_parser("model-up"); p.add_argument("model")
    args = ap.parse_args()
    skills = find_skills()
    {"skills": cmd_skills, "status": cmd_status, "start": cmd_start, "review": cmd_review,
     "breach": cmd_breach, "report": cmd_report,
     "notify": cmd_notify, "models": cmd_models, "model-down": cmd_model_down,
     "model-up": cmd_model_up}[args.cmd](args, skills)


if __name__ == "__main__":
    main()
