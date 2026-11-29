# Work

My work as a CRM, lifecycle and growth marketer. This file is a map: read the area's CLAUDE.md before working there, and open an agent or skill only when its job is asked for.

The main session runs as the orchestrator (`.claude/agents/orchestrator.md`). The demo company is Planlicht, fictional; all data is synthetic.

## Map
| Area | Context | Agents (and skills) |
|---|---|---|
| Company | `company/CLAUDE.md` | none: documents every agent reads, never edits |
| B2C Marketing | `B2C Marketing/CLAUDE.md` | b2c-strategy, copy, segments, design |
| B2B Marketing (DRAFT) | `B2B Marketing/CLAUDE.md` | b2b-strategy, product-positioning, demand-generation, content-nurturing |
| Data Analysis | `Data Analysis/CLAUDE.md` | reporting; crm-experiment-recap: /my-reports, /run-tests |
| Checks | `checks/*/CLAUDE.md` | compliance, brand, strategy-fit |
| ML Learning | `ML Learning/CLAUDE.md` | none yet |
| Orchestrator | `orchestrator/team.md` | orchestrator, grader; /one-on-one, /skill-interview |

Paths in a folder's files are relative to that folder.

## Rules and guards
- `.claude/rules/always.md`: drafts only, no invented numbers, reviewers flag and block, models by difficulty, Telegram.
- `.claude/rules/corrections.md`: a correction I approve twice becomes a rule.
- `.claude/hooks/`: personal data and keys are blocked in files and commits; a session cannot end with an unchecked draft.

## How a job runs
`python3 orchestrator/hq.py route "<request>"` gives the chain. Each agent starts with `hq.py start`, checks are recorded with `hq.py check`, and the result comes back to me with its flags. Nothing is sent, posted or booked without my yes to the exact text.

## From my phone
`claude --channels plugin:telegram@claude-plugins-official` starts a session I can reach on Telegram.

## Keep this map current
A new agent or skill gets one name here and one line in its area's CLAUDE.md. Nothing else goes in this file.
