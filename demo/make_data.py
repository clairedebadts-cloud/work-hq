"""Write the synthetic demo data for Planlicht, a fictional planning app.

Seeded, so every run writes the same files. IDs only: no names, emails, phone
numbers or addresses. Run from Work/:  python3 demo/make_data.py
"""

import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
TODAY = date(2026, 11, 29)
rng = random.Random(2027)

B2C = WORK / "B2C Marketing"
REPORTING = WORK / "Data Analysis" / "reporting" / "data"


def write(path: Path, header: list, rows: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print(f"{path.relative_to(WORK)}: {len(rows)} rows")


# ------------------------------------------------------------ customers, orders

PRODUCTS = {"addon_pack": (4.99, 3.80), "plus_monthly": (6.99, 4.90), "plus_yearly": (69.00, 52.00)}


def customers_and_orders():
    customers, orders = [], []
    n_order = 0
    for i in range(1, 601):
        cid = f"C{i:04d}"
        country = rng.choices(["DE", "FR", "NL"], [5, 3, 2])[0]
        signup = TODAY - timedelta(days=rng.randint(30, 900))
        # Value profile: mass (small baskets), middle, small price-insensitive group
        profile = rng.choices(["none", "mass", "middle", "premium"], [30, 40, 22, 8])[0]
        consent = rng.random() < 0.85
        push = rng.random() < 0.45
        last_order = None
        if profile != "none":
            # About a third of buyers have lapsed: last order more than 90 days ago
            lapsed = rng.random() < 0.33
            last = TODAY - timedelta(days=rng.randint(91, 400) if lapsed else rng.randint(1, 89))
            if last < signup:
                last = signup + timedelta(days=1)
            count = {"mass": rng.randint(1, 3), "middle": rng.randint(3, 8), "premium": rng.randint(2, 5)}[profile]
            for k in range(count):
                d = last - timedelta(days=30 * k + rng.randint(0, 10))
                if d < signup:
                    break
                product = {"mass": "addon_pack", "middle": "plus_monthly",
                           "premium": rng.choice(["plus_yearly", "addon_pack"])}[profile]
                price, cost = PRODUCTS[product]
                n_order += 1
                orders.append([f"O{n_order:05d}", cid, d.isoformat(), product, f"{price:.2f}",
                               f"{price - cost:.2f}"])
            last_order = last
        plan = "plus" if profile in ("middle", "premium") and last_order and (TODAY - last_order).days <= 90 else "free"
        active = rng.random() < (0.7 if last_order and (TODAY - last_order).days <= 90 else 0.25)
        customers.append([cid, country, signup.isoformat(), plan, "yes" if active else "no",
                          "yes" if consent else "no", "yes" if push else "no"])
    write(B2C / "segments" / "data" / "customers.csv",
          ["customer_id", "country", "signup_date", "plan", "app_active_30d", "email_consent", "push_opt_in"],
          customers)
    orders.sort(key=lambda r: r[2])
    write(B2C / "segments" / "data" / "orders.csv",
          ["order_id", "customer_id", "order_date", "product", "amount_eur", "margin_eur"], orders)


# ------------------------------------------------------------ past texts, events

TEXTS = [
    # id, channel, sent, segment, test_type, subject, body, open, click, conv, bot share
    ("T01", "email", "2026-08-04", "lapsed_90d", "new_segment", "Your week, calmer again",
     "Pick up where you left off. Your plans are still here.", .34, .060, .022, .10),
    ("T02", "email", "2026-08-18", "active_free", "subject", "Plan Sunday in 5 minutes",
     "A short weekly review keeps Monday calm.", .41, .072, .018, .08),
    ("T03", "email", "2026-08-18", "active_free", "subject", "NEW: weekly review template!!",
     "Try the weekly review template today.", .44, .050, .009, .20),
    ("T04", "email", "2026-09-01", "lapsed_90d", "button", "We kept your plans safe",
     "Your lists and notes are waiting. Open Planlicht.", .31, .055, .020, .12),
    ("T05", "email", "2026-09-15", "plus", "layout", "Three calm ways to use Plus",
     "Themes, templates and shared lists, all in Plus.", .39, .081, .025, .07),
    ("T06", "email", "2026-09-29", "lapsed_90d", "subject", "LAST CHANCE: 20% off Plus",
     "Only today: 20% off Plus.", .37, .064, .011, .25),
    ("T07", "email", "2026-10-13", "active_free", "new_segment", "Your plans, now on every device",
     "Sync your week between phone and laptop.", .36, .066, .021, .09),
    ("T08", "email", "2026-10-27", "lapsed_90d", "button", "A quiet start to your week",
     "One list, one plan, one calm week. Come back to Planlicht.", .35, .074, .031, .08),
    ("T09", "push", "2026-11-03", "active_free", "new_segment", "Sunday review?",
     "Five minutes now, a calmer Monday.", .00, .110, .015, .00),
    ("T10", "push", "2026-11-10", "plus", "new_segment", "New theme: Nebel",
     "A softer look for winter. Try it in Plus.", .00, .095, .012, .00),
]


def past_texts_and_events():
    texts, events = [], []
    for tid, channel, sent, seg, ttype, subject, body, p_open, p_click, p_conv, p_bot in TEXTS:
        deliveries = rng.randint(380, 420)
        texts.append([tid, channel, sent, seg, ttype, subject, body, deliveries])
        t0 = datetime.fromisoformat(sent + "T08:00:00")
        for r in range(1, deliveries + 1):
            rid = f"{tid}-R{r:03d}"
            t_open = t0 + timedelta(minutes=rng.randint(1, 2000))
            if channel == "email" and rng.random() < p_bot:
                # Bot: open and click at the same second, never converts
                events += [[tid, rid, "open", t_open.isoformat()], [tid, rid, "click", t_open.isoformat()]]
                continue
            opened = channel == "push" or rng.random() < p_open
            if channel == "email" and opened:
                events.append([tid, rid, "open", t_open.isoformat()])
            clicked = opened and rng.random() < (p_click / max(p_open, 0.01) if channel == "email" else p_click)
            if clicked:
                t_click = t_open + timedelta(seconds=rng.randint(20, 600))
                events.append([tid, rid, "click", t_click.isoformat()])
            # Conversions: mostly after a click, some opened and bought later on the website
            p = p_conv / (p_click if clicked else 1) * (0.8 if clicked else 0.2 / max(p_open, 0.01))
            if opened and rng.random() < min(p, 0.9):
                t_conv = t_open + timedelta(hours=rng.randint(1, 72))
                events.append([tid, rid, "conversion", t_conv.isoformat()])
    write(B2C / "copy" / "data" / "past-texts.csv",
          ["text_id", "channel", "sent_date", "segment", "test_type", "subject_or_title", "body", "deliveries"],
          texts)
    events.sort(key=lambda e: (e[0], e[3]))
    write(B2C / "copy" / "data" / "events.csv", ["text_id", "recipient_id", "event", "ts"], events)


# ------------------------------------------------------------ daily campaign metrics


def daily(weeks: int, shape: str) -> list:
    """Email metrics per day. shape: normal, drop (abrupt drop in the last week),
    fatigue (slow decline), delivery (deliveries fall below the usual level)."""
    rows = []
    start = TODAY - timedelta(days=7 * weeks)
    for d in range(7 * weeks):
        day = start + timedelta(days=d)
        week = d // 7
        sends = rng.randint(1900, 2100)
        delivery_rate, ctr, cr = 0.985, 0.064, 0.0200
        if shape == "fatigue":
            ctr *= 1 - 0.035 * week
            cr *= 1 - 0.035 * week
        if shape == "drop" and week == weeks - 1:
            ctr *= 0.91
            cr *= 0.92
        if shape == "delivery" and week == weeks - 1 and day.weekday() >= 2:
            delivery_rate = 0.90
        deliveries = round(sends * delivery_rate * rng.uniform(0.998, 1.002))
        opens = round(deliveries * 0.38 * rng.uniform(0.97, 1.03))
        clicks = round(deliveries * ctr * rng.uniform(0.98, 1.02))
        conversions = round(deliveries * cr * rng.uniform(0.98, 1.02))
        rows.append([day.isoformat(), "email", sends, deliveries, opens, clicks, conversions])
    return rows


DAILY_HEADER = ["date", "channel", "sends", "deliveries", "unique_opens_no_bots", "unique_clicks", "conversions"]


def reporting():
    write(REPORTING / "campaign_daily.csv", DAILY_HEADER, daily(8, "drop"))
    write(REPORTING / "examples" / "normal.csv", DAILY_HEADER, daily(8, "normal"))
    write(REPORTING / "examples" / "fatigue.csv", DAILY_HEADER, daily(8, "fatigue"))
    write(REPORTING / "examples" / "delivery-issue.csv", DAILY_HEADER, daily(8, "delivery"))
    write(REPORTING / "test-calendar.csv",
          ["test_id", "start_date", "end_date", "channel", "segment", "test_type", "variants", "status", "source"],
          [["X01", "2026-11-02", "2026-11-15", "email", "active_free", "subject", 2, "done", "data"],
           ["X02", "2026-11-16", "2026-11-29", "email", "plus", "layout", 3, "running", "data"],
           ["X03", "2026-11-23", "2026-12-06", "push", "active_free", "button", 2, "running", "strategy"],
           ["X04", "2026-11-30", "2026-12-06", "email", "lapsed_90d", "new_segment", 1, "planned", "strategy"]])


if __name__ == "__main__":
    customers_and_orders()
    past_texts_and_events()
    reporting()
