---
name: b2c-strategy-plan
description: Writes a B2C strategy plan for the human to approve. Preloaded by the b2c-strategy agent.
---

## The plan, in this order
1. The question, in one sentence.
2. Which 2027 goal and KPI it serves (from company/strategy.md), and the current value if a report gives it.
3. The recommendation in three to five lines: audience, channel, message, timing.
4. How success is measured: KPI, target, by when.
5. What it needs: segments, copy, design, tests (checked later with `hq.py capacity`), budget as a recommendation only.
6. Risks and what is not known.

## What a good result looks like
- Never: anything in "Not in scope", a discount above 20%, a price change, or spending budget.
- Must: every number traces to a file the orchestrator gave you; otherwise say it is missing.
- Must: fits this quarter's focus, or says plainly why it departs from it.
- Judgement: the simplest plan that moves the KPI.
