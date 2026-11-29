"""Plain checks for the orchestrator's team rules. Run: python3 orchestrator/selftest.py"""

import json
import tempfile
from datetime import date
from pathlib import Path

import teamwork
import trust

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "config.json").read_text())


def test_handover():
    pf = trust.PersonnelFile(skill="team/copy")
    for i in range(4):
        teamwork.record_grade(pf, True, True, 5)
    assert pf.reviewer == "me" and pf.agreement_streak == 4
    teamwork.record_grade(pf, False, False, 5)
    assert pf.reviewer == "orchestrator", "five matches in a row hand clear checks over"
    assert "orchestrator" in teamwork.record_grade(pf, None, True, 5)
    teamwork.record_grade(pf, True, False, 5)
    assert pf.reviewer == "me" and pf.agreement_streak == 0, "a disagreement hands review back"
    try:
        teamwork.record_grade(pf, None, True, 5)
        raise AssertionError("my grade is required while I review")
    except ValueError:
        pass


def test_cadence():
    a, b = trust.PersonnelFile(skill="a"), trust.PersonnelFile(skill="b")
    assert teamwork.cadence([a, b]) == "daily"
    a.level, b.level = 1, 2
    assert teamwork.cadence([a, b]) == "weekly"
    a.level = 3
    assert teamwork.cadence([a, b]) == "monthly"
    b.supervision_left = 2
    assert teamwork.cadence([a, b]) == "daily", "close supervision means daily check-ins"
    today = date(2026, 12, 1)
    assert teamwork.checkin_due(None, "weekly", today)
    assert not teamwork.checkin_due("2026-11-28", "weekly", today)
    assert teamwork.checkin_due("2026-11-30", "daily", today)


def test_checks():
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        draft = work / "B2C Marketing" / "copy" / "drafts" / "email.md"
        draft.parent.mkdir(parents=True)
        draft.write_text("Subject: hello\n")
        (draft.parent / "README.md").write_text("ignored\n")
        tests = draft.parent / "tests" / "case.md"
        tests.parent.mkdir()
        tests.write_text("ignored\n")
        pats, req = CONFIG["checks"]["drafts"], CONFIG["checks"]["required"]
        rel = "B2C Marketing/copy/drafts/email.md"
        checks = {}
        assert teamwork.drafts_needing_checks(work, pats, req, checks) == [(rel, ["compliance", "brand"])]
        teamwork.record_check(checks, rel, "compliance", "ready", teamwork.file_digest(draft), "2026-11-29")
        teamwork.record_check(checks, rel, "brand", "flag", teamwork.file_digest(draft), "2026-11-29")
        assert teamwork.drafts_needing_checks(work, pats, req, checks) == []
        draft.write_text("Subject: changed\n")
        assert teamwork.drafts_needing_checks(work, pats, req, checks) == [(rel, ["compliance", "brand"])], \
            "a draft changed after its check needs a new check"


def test_capacity():
    with tempfile.TemporaryDirectory() as tmp:
        cal = Path(tmp) / "cal.csv"
        cal.write_text("test_id,start_date,end_date,channel,segment,test_type,variants,status,source\n"
                       "A,2026-11-01,2026-11-20,email,x,subject,2,done,data\n"
                       "B,2026-11-20,2026-12-10,email,x,layout,3,running,data\n"
                       "C,2027-02-01,2027-02-10,email,x,layout,3,planned,data\n")
        cfg = {"max_parallel": 2, "tokens_per_test": 10, "token_budget": 100}
        c = teamwork.capacity(cal, cfg, date(2026, 11, 29))
        assert c["active"] == ["B"] and c["room"]
        cfg["max_parallel"] = 1
        assert not teamwork.capacity(cal, cfg, date(2026, 11, 29))["room"]


def test_route():
    drafts = {n for n, i in CONFIG["team"].items() if i.get("draft")}
    r = teamwork.route("Write next week's campaign email for customers who haven't ordered in 90 days",
                       CONFIG["routes"], drafts)
    assert r["chain"] == ["segments", "copy", "compliance", "brand"], r
    r = teamwork.route("Campaign email with a new banner", CONFIG["routes"], drafts)
    assert r["chain"] == ["segments", "copy", "design", "compliance", "brand"], r
    assert teamwork.route("Weekly report for the CRM team", CONFIG["routes"], drafts)["chain"][0] == "reporting"
    assert teamwork.route("Update the strategy for Q1", CONFIG["routes"], drafts)["chain"][0] == "b2c-strategy"
    assert teamwork.route("A new test idea for the push button", CONFIG["routes"], drafts)["name"] == "new test idea"
    assert "Draft roles" in teamwork.route("Score our B2B leads", CONFIG["routes"], drafts)["note"]
    assert teamwork.route("Book me a flight", CONFIG["routes"], drafts)["chain"] == ["me"]


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print(f"ok  {t.__name__}")
    print(f"{len(tests)} passed")
