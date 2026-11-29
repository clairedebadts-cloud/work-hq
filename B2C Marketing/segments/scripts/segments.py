"""Build customer segments from data/customers.csv and data/orders.csv.

Per customer:
- yes/no flags: paid_last_90d, app_active_30d, email_consent, push_opt_in
- categories: plan, country
- value group: low, mid or high by total margin, split at the tertiles of paying customers
- lifecycle: new (signed up in the last 60 days, never paid), never_paid, active (paid
  in the last 90 days), lapsed_90d (last paid order more than 90 days ago)

    python3 scripts/segments.py                       counts per lifecycle and value group
    python3 scripts/segments.py --segment lapsed_90d --channel email --out drafts/lapsed.csv

The output file holds customer IDs and segment fields only, never more. Run from the
segments folder (B2C Marketing/segments).
"""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
DATA = HERE / "data"
CONSENT = {"email": "email_consent", "push": "push_opt_in"}


def build(today: date):
    paid = defaultdict(list)
    for o in csv.DictReader(open(DATA / "orders.csv")):
        paid[o["customer_id"]].append((date.fromisoformat(o["order_date"]), float(o["margin_eur"])))
    margins = sorted(sum(m for _, m in v) for v in paid.values())
    cut = (margins[len(margins) // 3], margins[2 * len(margins) // 3]) if margins else (0, 0)
    rows = []
    for c in csv.DictReader(open(DATA / "customers.csv")):
        orders = paid.get(c["customer_id"], [])
        last = max((d for d, _ in orders), default=None)
        margin = sum(m for _, m in orders)
        if last is None:
            new = date.fromisoformat(c["signup_date"]) > today - timedelta(days=60)
            life = "new" if new else "never_paid"
            value = "none"
        else:
            life = "active" if last > today - timedelta(days=90) else "lapsed_90d"
            value = "low" if margin < cut[0] else "mid" if margin < cut[1] else "high"
        rows.append({"customer_id": c["customer_id"], "country": c["country"], "plan": c["plan"],
                     "lifecycle": life, "value_group": value,
                     "paid_last_90d": "yes" if life == "active" else "no",
                     "app_active_30d": c["app_active_30d"], "email_consent": c["email_consent"],
                     "push_opt_in": c["push_opt_in"]})
    return rows, cut


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--segment", help="a lifecycle, e.g. lapsed_90d")
    ap.add_argument("--channel", choices=sorted(CONSENT), help="keep only customers with consent for it")
    ap.add_argument("--out", help="write the segment's IDs and fields here (inside drafts/)")
    ap.add_argument("--today", default=date.today().isoformat())
    a = ap.parse_args()
    rows, cut = build(date.fromisoformat(a.today))
    print(f"{len(rows)} customers, reference date {a.today}. Value groups split at "
          f"EUR {cut[0]:.2f} and EUR {cut[1]:.2f} total margin.")
    print("lifecycle   " + "  ".join(f"{v:>5}" for v in ("none", "low", "mid", "high")) + "  total")
    by = Counter((r["lifecycle"], r["value_group"]) for r in rows)
    for life in ("new", "never_paid", "active", "lapsed_90d"):
        n = [by[(life, v)] for v in ("none", "low", "mid", "high")]
        print(f"{life:11} " + "  ".join(f"{x:>5}" for x in n) + f"  {sum(n):>5}")
    if not a.segment:
        return
    seg = [r for r in rows if r["lifecycle"] == a.segment]
    reach = [r for r in seg if not a.channel or r[CONSENT[a.channel]] == "yes"]
    print(f"\nSegment {a.segment}: {len(seg)} customers"
          + (f", {len(reach)} with {a.channel} consent ({100*len(reach)/max(len(seg),1):.0f}%)" if a.channel else ""))
    print("By country: " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(r["country"] for r in reach).items())))
    print("By value:   " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(r["value_group"] for r in reach).items())))
    if a.out:
        out = (HERE / a.out).resolve()
        if "drafts" not in out.relative_to(HERE).parts:
            raise SystemExit("Write segment files inside drafts/ only.")
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(reach[0]) if reach else ["customer_id"])
            w.writeheader(); w.writerows(reach)
        print(f"Wrote {len(reach)} rows to {out.relative_to(HERE)}.")


if __name__ == "__main__":
    main()
