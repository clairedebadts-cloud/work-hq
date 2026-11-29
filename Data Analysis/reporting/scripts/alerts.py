"""Sort the latest week of campaign results into one of three alerts, or none.

Weeks are 7-day blocks counted back from the last date in the file. Rates are
weekly sums: delivery rate = deliveries / sends, conversion rate = conversions /
deliveries. Thresholds live in config.json under "alerts".

1. delivery: this week's delivery rate is more than `delivery_drop_points` below the
   baseline. Technical problem: alert me now.
2. fatigue: the conversion rate fell week after week for `fatigue_weeks` weeks, by at
   least `fatigue_total_drop` in total, with half of that already before this week.
   Ask copy for a fresh variant.
3. abrupt: the baseline weeks were stable (within `stable_band`) and this week's
   conversion rate is at least `abrupt_drop` below them. Alert, then check the causes.

    python3 scripts/alerts.py                         data/campaign_daily.csv
    python3 scripts/alerts.py data/examples/fatigue.csv

Run from the reporting folder (Data Analysis/reporting). Exit code 1 when there is an alert.
"""

import csv
import json
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
CFG = json.loads((HERE / "config.json").read_text())["alerts"]


def weekly(path: Path, channel: str = "email"):
    rows = [r for r in csv.DictReader(open(path)) if r["channel"] == channel]
    last = max(date.fromisoformat(r["date"]) for r in rows)
    weeks = {}
    for r in rows:
        k = (last - date.fromisoformat(r["date"])).days // 7  # 0 = this week
        w = weeks.setdefault(k, {"sends": 0, "deliveries": 0, "conversions": 0, "days": 0})
        for f in ("sends", "deliveries", "conversions"):
            w[f] += int(r[f])
        w["days"] += 1
    out = []
    for k in sorted(weeks, reverse=True):  # oldest first
        w = weeks[k]
        if w["days"] < 7:
            continue
        out.append({"ends": (last - timedelta(days=7 * k)).isoformat(),
                    "delivery": w["deliveries"] / w["sends"], "conv": w["conversions"] / w["deliveries"]})
    return out


def classify(weeks):
    n = CFG["baseline_weeks"]
    if len(weeks) < n + 1:
        return None, "not enough full weeks to compare"
    now, base = weeks[-1], weeks[-1 - n:-1]
    base_del = sum(w["delivery"] for w in base) / n
    base_conv = sum(w["conv"] for w in base) / n
    if now["delivery"] < base_del - CFG["delivery_drop_points"]:
        return "delivery", (f"delivery rate {now['delivery']:.1%} against {base_del:.1%} usual. "
                            "Technical: check sending domain, bounces and blocklists. Alert me now.")
    f = CFG["fatigue_weeks"]
    trend = [w["conv"] for w in weeks[-1 - f:]]
    falling = all(b < a for a, b in zip(trend, trend[1:]))
    # Fatigue builds up: half the total decline must be there before this week,
    # so one sudden drop after flat, slightly noisy weeks is not mistaken for it.
    underway = trend[-2] <= trend[0] * (1 - CFG["fatigue_total_drop"] / 2)
    if falling and underway and trend[-1] <= trend[0] * (1 - CFG["fatigue_total_drop"]):
        return "fatigue", (f"conversion rate fell {f} weeks in a row, {trend[0]:.2%} to {trend[-1]:.2%}. "
                           "Fatigue: ask copy for a fresh variant.")
    lo, hi = min(w["conv"] for w in base), max(w["conv"] for w in base)
    stable = hi <= lo * (1 + CFG["stable_band"])
    change = now["conv"] / base_conv - 1
    if stable and change <= -CFG["abrupt_drop"]:
        return "abrupt", (f"conversion rate {now['conv']:.2%} against {base_conv:.2%} usual ({change:+.1%}) "
                          "in one week. Alert: check tracking, the landing page and the send itself.")
    return None, f"no alert (conversion {now['conv']:.2%}, usual {base_conv:.2%}, {change:+.1%})"


def main():
    path = HERE / (sys.argv[1] if len(sys.argv) > 1 else "data/campaign_daily.csv")
    weeks = weekly(path)
    kind, text = classify(weeks)
    print(f"{path.relative_to(HERE)}: week ending {weeks[-1]['ends']}")
    print(f"ALERT {kind}: {text}" if kind else text)
    if kind:
        print("Raise it: python3 orchestrator/hq.py notify data_alert reporting "
              f"'Data Analysis/reporting/{path.relative_to(HERE)}' (from Work)")
    sys.exit(1 if kind else 0)


if __name__ == "__main__":
    main()
