"""Trust ladder: how often the orchestrator holds a 1:1 review with each skill.

Works like managing a new hire. Every task is reviewed during onboarding,
reviews become less frequent as the skill proves itself, and a bad result
brings the check-ins straight back. Hard rules (house rules and each skill's own checks) are not part of this
ladder: they apply to every single run, whatever the trust level.
"""

from dataclasses import dataclass, field, asdict

PASS_SCORE = 4.0  # rubric average out of 5 needed to pass a review

SUPERVISION_TASKS = 3     # tasks of close supervision after a serious mistake
REPEAT_WINDOW = 10        # a second breach within this many tasks is a pattern
SOLID_TRACK_RECORD = 8    # passed reviews that earn the benefit of the doubt

LEVELS = [
    {
        "name": "Onboarding",
        "review_every": 1,      # review every task
        "spot_audit": 0.0,
        "promote_after": 3,     # consecutive passed reviews to move up
        "feedback": "detailed",  # every issue, with the reason and the fix
    },
    {
        "name": "Developing",
        "review_every": 2,
        "spot_audit": 0.0,
        "promote_after": 2,
        "feedback": "focused",   # top two issues only
    },
    {
        "name": "Trusted",
        "review_every": 3,
        "spot_audit": 0.10,
        "promote_after": 2,
        "feedback": "summary",   # one line
    },
    {
        "name": "Autonomous",
        "review_every": None,    # no scheduled reviews
        "spot_audit": 0.15,      # random spot checks only
        "promote_after": None,
        "feedback": "exceptions",  # feedback only when something is wrong
    },
]


@dataclass
class PersonnelFile:
    """Everything the orchestrator remembers about one skill."""

    skill: str
    level: int = 0
    runs_since_review: int = 0
    passes_at_level: int = 0
    consecutive_fails: int = 0
    follow_up_due: bool = False
    notes: list = field(default_factory=list)       # open feedback for the skill
    history: list = field(default_factory=list)     # one entry per run
    escalations: list = field(default_factory=list)
    model_fp: str = ""      # which model earned this trust ("who" was hired)
    prompt_fp: str = ""     # which skill version (the job description and its tools)
    supervision_left: int = 0
    return_level: int = 0
    passed_reviews: int = 0   # lifetime track record
    incidents: list = field(default_factory=list)   # runs with a guardrail breach
    runs: int = 0                 # runs started
    awaiting_review: bool = False # a 1:1 was due on the last run and not recorded yet
    skill_text: str = ""          # last SKILL.md seen, to size any edit
    reviewer: str = "me"          # who reviews: me, or the orchestrator after enough agreement
    agreement_streak: int = 0     # blind grades in a row that matched mine

    @property
    def supervised(self) -> bool:
        return self.supervision_left > 0

    @property
    def level_name(self) -> str:
        return "Close supervision" if self.supervised else LEVELS[self.level]["name"]

    @property
    def feedback_depth(self) -> str:
        return "detailed" if self.supervised else LEVELS[self.level]["feedback"]

    def to_dict(self) -> dict:
        d = asdict(self)
        d["level_name"] = self.level_name
        return d


def decide_review(pf: PersonnelFile, rng, soft_warnings: list) -> tuple[bool, str]:
    """Return (hold a 1:1?, reason)."""
    lvl = LEVELS[pf.level]
    if pf.supervised:
        return True, "close supervision"
    if pf.follow_up_due:
        return True, "follow-up"
    if soft_warnings:
        return True, "unscheduled: guardrail warning"
    every = lvl["review_every"]
    if every is not None and pf.runs_since_review + 1 >= every:
        return True, "scheduled"
    if lvl["spot_audit"] and rng.random() < lvl["spot_audit"]:
        return True, "spot audit"
    return False, "not due"


def record_skip(pf: PersonnelFile) -> None:
    pf.runs_since_review += 1


def _start_supervision(pf: PersonnelFile, return_level: int) -> None:
    pf.supervision_left = SUPERVISION_TASKS
    pf.return_level = return_level
    pf.passes_at_level = 0
    pf.runs_since_review = 0


def record_review(pf: PersonnelFile, passed: bool) -> str:
    """Update the file after a 1:1. Returns a short description of the move."""
    pf.runs_since_review = 0
    pf.follow_up_due = False

    if pf.supervised:
        if passed:
            pf.passed_reviews += 1
            pf.consecutive_fails = 0
            pf.supervision_left -= 1
            if not pf.supervised:
                pf.level = pf.return_level
                return f"supervision over, back to {pf.level_name}"
            return f"supervision: {pf.supervision_left} task(s) to go"
        pf.return_level = max(0, pf.return_level - 1)
        pf.supervision_left = SUPERVISION_TASKS
        return f"supervision extended, will return to {LEVELS[pf.return_level]['name']}"

    if passed:
        pf.passed_reviews += 1
        pf.consecutive_fails = 0
        pf.passes_at_level += 1
        target = LEVELS[pf.level]["promote_after"]
        if target is not None and pf.passes_at_level >= target:
            pf.level += 1
            pf.passes_at_level = 0
            return f"promoted to {pf.level_name}"
        return "stays"

    pf.consecutive_fails += 1
    pf.passes_at_level = 0
    pf.follow_up_due = True  # next task is always reviewed
    if pf.consecutive_fails >= 2:
        _start_supervision(pf, max(0, pf.level - 1))
        return "two failed reviews in a row: close supervision"
    if pf.level > 0:
        pf.level -= 1
        return f"moved down to {pf.level_name}"
    return "stays in Onboarding"


def record_breach(pf: PersonnelFile, run: int) -> str:
    """A blocking guardrail fired. The output is held and a human is told.

    Like a serious mistake by an employee: close supervision for a few tasks,
    then back to work. A solid track record earns the same level back; a
    thinner one comes back one level lower. Only a repeat within a short
    window is treated as a pattern and means starting over.
    """
    repeat = any(run - r <= REPEAT_WINDOW for r in pf.incidents)
    pf.incidents.append(run)
    pf.consecutive_fails += 1
    if repeat:
        pf.level = 0
        pf.supervision_left = 0
        pf.passes_at_level = 0
        pf.follow_up_due = True
        return "second breach in a short time: back to Onboarding"
    back_to = pf.level if pf.passed_reviews >= SOLID_TRACK_RECORD else max(0, pf.level - 1)
    _start_supervision(pf, back_to)
    return (f"close supervision for {SUPERVISION_TASKS} tasks, "
            f"then back to {LEVELS[back_to]['name']}")


def record_new_model(pf: PersonnelFile, fp: str) -> str:
    """A different model is a different person: this one really is a new hire."""
    pf.model_fp = fp
    pf.level = 0
    pf.supervision_left = 0
    pf.passes_at_level = 0
    pf.runs_since_review = 0
    pf.consecutive_fails = 0
    pf.follow_up_due = True
    return "new model: onboarding as a new hire"


def record_skill_fix(pf: PersonnelFile, fp: str) -> str:
    """Same model, a small fix to the skill (a lesson added): check the next run."""
    pf.prompt_fp = fp
    pf.follow_up_due = True
    return "small skill fix: next run reviewed"


def record_new_prompt(pf: PersonnelFile, fp: str) -> str:
    """Same model, updated skill: a changed job description, not a new hire."""
    pf.prompt_fp = fp
    pf.follow_up_due = True  # first task under the new brief is reviewed
    if pf.level > 1 and not pf.supervised:
        pf.level = 1
        pf.passes_at_level = 0
        return "skill updated: back to Developing while it settles in"
    return "skill updated: next task reviewed"
