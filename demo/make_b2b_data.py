"""Synthetic B2B leads for the demand-generation agent. Seeded, IDs only, no names,
emails or companies. Kept separate from make_data.py so the B2C files never change.

    python3 demo/make_b2b_data.py
"""

import csv
import random
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
OUT = WORK / "B2B Marketing" / "demand-generation" / "data" / "leads.csv"
SOURCES = ["trial_signup", "webinar", "content_download", "referral", "organic"]
SIZES = ["1-9", "10-49", "50-249"]


def main():
    rng = random.Random(2027)
    rows = []
    for i in range(1, 201):
        source = rng.choices(SOURCES, weights=[2, 2, 3, 1, 3])[0]
        trial = "yes" if source == "trial_signup" or rng.random() < 0.15 else "no"
        rows.append([f"L{i:04d}", rng.choice(["DE", "FR", "NL"]), rng.choices(SIZES, weights=[5, 4, 1])[0],
                     source, "yes" if rng.random() < (0.6 if trial == "yes" else 0.25) else "no", trial,
                     rng.choice([0, 0, 3, 5, 8, 12, 20]) if trial == "yes" else 0,
                     rng.randint(0, 90), "yes" if rng.random() < 0.8 else "no"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["lead_id", "country", "company_size", "source", "visited_pricing", "trial_started",
                    "seats_requested", "days_since_last_touch", "email_consent"])
        w.writerows(rows)
    print(f"Wrote {len(rows)} leads to {OUT.relative_to(WORK)}")


if __name__ == "__main__":
    main()
