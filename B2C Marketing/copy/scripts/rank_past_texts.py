"""Rank past texts: conversions first, then opens without bots, then unique clicks.

A bot is a recipient with an open and a click at the same second on the same text:
its opens and clicks are left out. Rates are against deliveries.

    python3 scripts/rank_past_texts.py                     every text, best first
    python3 scripts/rank_past_texts.py --segment lapsed_90d --channel email
    python3 scripts/rank_past_texts.py --test X04          how many variants that test needs

Run from the copy folder (B2C Marketing/copy). Reads data/ only.
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "data"
CALENDAR = HERE.parents[1] / "Data Analysis" / "reporting" / "data" / "test-calendar.csv"


def rank(segment=None, channel=None):
    texts = list(csv.DictReader(open(DATA / "past-texts.csv")))
    seen = defaultdict(lambda: defaultdict(set))  # (text, recipient) -> event -> timestamps
    for e in csv.DictReader(open(DATA / "events.csv")):
        seen[(e["text_id"], e["recipient_id"])][e["event"]].add(e["ts"])
    stats = defaultdict(lambda: {"conv": 0, "opens": 0, "clicks": 0, "bots": 0})
    for (tid, _), ev in seen.items():
        s = stats[tid]
        bot = bool(ev["open"] & ev["click"])
        s["bots"] += bot
        s["conv"] += bool(ev["conversion"])
        if not bot:
            s["opens"] += bool(ev["open"])
            s["clicks"] += bool(ev["click"])
    rows = []
    for t in texts:
        if (segment and t["segment"] != segment) or (channel and t["channel"] != channel):
            continue
        d = int(t["deliveries"]) or 1
        s = stats[t["text_id"]]
        rows.append({**t, "conv_rate": s["conv"] / d, "open_rate": s["opens"] / d,
                     "click_rate": s["clicks"] / d, "bots": s["bots"], "small_sample": d < 100})
    rows.sort(key=lambda r: (r["small_sample"], -r["conv_rate"], -r["open_rate"], -r["click_rate"]))
    return rows


def variants(test_id):
    for t in csv.DictReader(open(CALENDAR)):
        if t["test_id"] == test_id:
            return t
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--segment"); ap.add_argument("--channel"); ap.add_argument("--test")
    a = ap.parse_args()
    if a.test:
        t = variants(a.test)
        if not t:
            raise SystemExit(f"No test {a.test} in the test calendar.")
        print(f"{a.test}: {t['channel']} to {t['segment']}, {t['test_type']}, "
              f"{t['variants']} variant(s), {t['start_date']} to {t['end_date']}, status {t['status']}.")
        return
    print("rank text  channel segment       conv%  opens%  clicks%  bots  deliveries  subject")
    for i, r in enumerate(rank(a.segment, a.channel), 1):
        note = "  (too few deliveries to judge)" if r["small_sample"] else ""
        print(f"{i:>4} {r['text_id']:5} {r['channel']:7} {r['segment']:12} {100*r['conv_rate']:6.1f} "
              f"{100*r['open_rate']:7.1f} {100*r['click_rate']:8.1f} {r['bots']:5} {r['deliveries']:>11}  "
              f"{r['subject_or_title']}{note}")


if __name__ == "__main__":
    main()
