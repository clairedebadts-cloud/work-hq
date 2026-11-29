# Work

My work as a CRM, lifecycle and growth marketer. This file is a map: read the area's CLAUDE.md before working there, and open a skill only when its job is asked for.

## Map
| Area | Context | Skills (jobs) |
|---|---|---|
| Data Analysis | `Data Analysis/CLAUDE.md` | crm-experiment-recap: /my-reports, /run-tests |
| B2C Marketing | `B2C Marketing/CLAUDE.md` | none yet |
| B2B Marketing | `B2B Marketing/CLAUDE.md` | none yet |
| ML Learning | `ML Learning/CLAUDE.md` | none yet |
| Work-wide | `.claude/rules/` | /one-on-one, /skill-interview |

Each project folder has its own CLAUDE.md, rules and skills. Paths in a project's files are relative to that project's folder.

## Rules
`.claude/rules/` holds the house rules for every area:
- `always.md`: drafts only, no invented numbers, reviewers flag and block, never rewrite.
- `corrections.md`: how a correction I approve twice becomes an explicit rule.

## How a job runs
1. Find the job's skill in the map, or ask which one is meant.
2. Wrap it in /one-on-one: the orchestrator decides whether this run gets a review.
3. Drafts only. Nothing is sent, posted or booked without my yes to the exact text.

## Models
Opus 5.5 for complex work, agents and coding; Sonnet 5.5 for writing and daily tasks; Haiku 5.5 for yes/no and classification. Tiers: `orchestrator/config.json`. Rules: `.claude/rules/always.md`.

## From my phone
Start a session I can reach on Telegram with `claude --channels plugin:telegram@claude-plugins-official`. Rules for it are in `.claude/rules/always.md`.

## Keep this map current
A new skill or project gets one row or one name here and one line in its area's CLAUDE.md. Nothing else goes in this file.
