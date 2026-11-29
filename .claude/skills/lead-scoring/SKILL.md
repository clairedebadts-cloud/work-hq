---
name: lead-scoring
description: Scores Team plan leads with scripts/lead_score.py and routes them - A to the human, B to nurturing. Preloaded by the demand-generation agent. DRAFT.
---

Paths are relative to `B2B Marketing/demand-generation/`.

## Steps
1. Run `python3 scripts/lead_score.py --out drafts/<date>-lead-scores.csv`.
2. Return: the counts per grade, how many B leads have email consent, the top 10 IDs with scores, and the file path.
3. A leads: list them for the human to decide. B leads with `nurture_ok = yes`: hand the file to content-nurturing through the orchestrator.
4. If the points in config.json look wrong for the data (for example most leads are A), say so and propose new points; change config.json only after the human's yes.

## What a good result looks like
- Never: a score that did not come from the script, or any lead contacted.
- Never: a lead without email consent in a nurturing list.
- Must: the grade thresholds used are named.
