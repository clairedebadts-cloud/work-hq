---
name: test-calendar
description: Owns the test calendar (data/test-calendar.csv). Checks capacity for a new test idea and adds it only after the human's OK. Preloaded by the reporting agent.
---

Paths are relative to `Data Analysis/reporting/`.

## A new test idea
1. Write the test in one line: channel, segment, test type, variants, dates, and which KPI it serves.
2. Run `python3 orchestrator/hq.py capacity` from Work. Quote its answer: tests running or planned, the limit, the token estimate.
3. If there is no room, say which tests end when, and stop.
4. If there is room, ask the human. Only after the OK, add one row to `data/test-calendar.csv` with status `planned` and source `data` or `strategy`.
5. Tell the orchestrator so copy writes exactly the number of variants in the row.

## What a good result looks like
- Never: a row added without the human's OK.
- Never: more tests running at once than `max_parallel` in orchestrator/config.json.
- Must: every test names its KPI and its end date.
