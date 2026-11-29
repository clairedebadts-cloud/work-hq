# Demo data

`python3 demo/make_data.py` (from Work/) writes the synthetic data for Planlicht, a fictional planning app, into each agent's data/ folder. Seeded, so it always writes the same files. IDs only: no names, emails, phone numbers or addresses.

| File | Used by |
|---|---|
| `B2C Marketing/segments/data/customers.csv`, `orders.csv` | segments |
| `B2C Marketing/copy/data/past-texts.csv`, `events.csv` | copy (bots: an open and a click at the same second) |
| `Data Analysis/reporting/data/campaign_daily.csv` | reporting: the last week has an abrupt drop |
| `Data Analysis/reporting/data/examples/` | normal, fatigue and delivery-issue weeks, to test the alerts |
| `Data Analysis/reporting/data/test-calendar.csv` | reporting owns it; copy reads the test type |
| `B2B Marketing/demand-generation/data/leads.csv` | demand-generation (written by `python3 demo/make_b2b_data.py`) |
