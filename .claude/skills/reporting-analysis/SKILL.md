---
name: reporting-analysis
description: Writes a campaign report following the analyst template - load, look at the shape, log the cleaning, show intermediate results, state caveats. Preloaded by the reporting agent.
---

Paths are relative to `Data Analysis/reporting/`.

## The analyst template, in this order
1. **Question and period.** What the report answers, which dates, which channel.
2. **Load.** Which files, how many rows, the date range. Use a short Python script, not mental arithmetic.
3. **Shape.** Columns, missing values, duplicates, days missing. Say what you found.
4. **Cleaning log.** Every change, one line each, with the row count before and after. Opens are already without bots (`unique_opens_no_bots`).
5. **Intermediate results.** Weekly sends, deliveries, delivery rate, open rate, click rate, conversion rate (all against deliveries, delivery rate against sends).
6. **Alerts.** Run `python3 scripts/alerts.py` and quote its line.
7. **Answer.** Three lines: what happened, how big, what to do next.
8. **Caveats.** What the data cannot tell (no significance test, one channel, synthetic data).

Save as `drafts/<date>-<weekly|monthly|quarterly|yearly>-report.md`.

## What a good result looks like
- Never: a number that is not traced to a file, a script output or a sum shown in the report.
- Never: a "winner" without a significance test in the files.
- Must: the cleaning log has row counts before and after.
- Must: the alert line from alerts.py is quoted, or "no alert".
- Judgement: a reader with no analytics background knows what happened and what to do.
