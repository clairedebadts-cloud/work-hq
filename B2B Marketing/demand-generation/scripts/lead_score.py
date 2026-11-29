"""Score B2B leads with the points in config.json and grade them A, B or C.

A: sales-ready, goes to the human for a decision. B: nurture. C: keep warm, no action.
Leads without email consent are scored but never put in a nurturing list.

    python3 scripts/lead_score.py                 counts per grade and the top 10
    python3 scripts/lead_score.py --out drafts/2026-11-30-lead-scores.csv

Run from the demand-generation folder (B2B Marketing/demand-generation). IDs only.
"""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
CFG = json.loads((HERE / "config.json").read_text())["lead_score"]


def score(lead: dict) -> int:
    s = CFG["trial_started"] * (lead["trial_started"] == "yes")
    s += CFG["visited_pricing"] * (lead["visited_pricing"] == "yes")
    s += min(int(lead["seats_requested"]) * CFG["seats_per_seat"], CFG["seats_max_points"])
    s += CFG["company_size"].get(lead["company_size"], 0) + CFG["source"].get(lead["source"], 0)
    days = int(lead["days_since_last_touch"])
    s += next((pts for limit, pts in sorted(((int(k), v) for k, v in CFG["recency"].items())) if days <= limit), 0)
    return s


def grade(s: int) -> str:
    return "A" if s >= CFG["grades"]["A"] else "B" if s >= CFG["grades"]["B"] else "C"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args()
    leads = list(csv.DictReader(open(HERE / "data" / "leads.csv")))
    for lead in leads:
        lead["score"] = score(lead)
        lead["grade"] = grade(lead["score"])
        lead["nurture_ok"] = "yes" if lead["email_consent"] == "yes" else "no"
    leads.sort(key=lambda r: -r["score"])
    g = Counter(r["grade"] for r in leads)
    print(f"{len(leads)} leads: A {g['A']} (sales-ready, for my decision), B {g['B']} (nurture), C {g['C']}.")
    print(f"B leads with email consent: {sum(1 for r in leads if r['grade'] == 'B' and r['nurture_ok'] == 'yes')}.")
    print("Top 10: " + ", ".join(f"{r['lead_id']} {r['score']}" for r in leads[:10]))
    if a.out:
        out = (HERE / a.out).resolve()
        if "drafts" not in out.relative_to(HERE).parts:
            raise SystemExit("Write score files inside drafts/ only.")
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["lead_id", "score", "grade", "nurture_ok"], extrasaction="ignore")
            w.writeheader(); w.writerows(leads)
        print(f"Wrote {len(leads)} rows to {out.relative_to(HERE)}.")


if __name__ == "__main__":
    main()
