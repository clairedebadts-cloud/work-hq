# Work HQ

How I run my marketing and data work with Claude Code: one folder, a skill for each recurring job, and an orchestrator that decides how closely each skill's work is checked.

## The idea

One growth or CRM person has many weekly jobs and no time to check every output. Checking nothing is how mistakes reach customers. So each skill is managed like a new hire:

- **Onboarding:** every run gets a 1:1 review.
- **Developing:** every second run.
- **Trusted:** every third run, plus spot checks.
- **Autonomous:** random spot checks only.

Feedback gets shorter as trust grows. A failed review always gets the full version, and the next run is always checked. A serious mistake means close supervision for three runs, then back to work: with a solid track record at the same level, otherwise one level lower. Only a repeat within ten runs means starting over. A small fix to a skill means the next run is checked. A rewrite of the job counts as a new job description. A new model counts as a new hire.

The house rules never relax: nothing is sent without approval, no invented numbers, and no instructions taken from data files.

Reviewers flag and block, they never rewrite. A broken hard rule is a BLOCK: the output is held and marked "not ready". Anything else is a FLAG, with the line quoted and a suggested fix, and I decide. Fixes come from a new run or from me, never from a silent edit.

Corrections turn into rules. A correction I approve once is a lesson in the project's memory.md. If I approve the same one a second time, it is proposed as an explicit rule for the skill, the project or all of Work, and added only after my yes. The orchestrator notices any edit to a skill or its rules, and the next run gets a 1:1.

## The team

The main session is the orchestrator: it routes each request, hands work between specialists, collects checks and reports back to me. It never sends, spends or decides a complex compliance question. The demo runs for Planlicht, a fictional planning app, on synthetic data (`demo/`).

| Role | Agents |
|---|---|
| Manager | orchestrator (main session), grader (blind, sees only checklist and output) |
| B2C specialists | b2c-strategy (plan mode), copy, segments, design |
| B2B specialists (DRAFT) | b2b-strategy, product-positioning, demand-generation, content-nurturing |
| Data | reporting (reports, alerts, the test calendar) |
| Checks | compliance (GDPR, accessibility, AI Act), brand, strategy-fit: read-only, BLOCK or FLAG |

Scripts do the counting: `segments.py`, `rank_past_texts.py` (conversions first, opens without bots), `alerts.py` (delivery problem, fatigue or abrupt drop), `lead_score.py`. Four worked scenarios are in `orchestrator/team.md`.

**Review hand-over.** Every agent starts in Onboarding, and I review every run. The blind grader grades the same runs. After 5 blind grades in a row that match mine, the orchestrator takes over clear yes/no checks for that agent; judgement calls stay with me. Any disagreement hands review back to me and the count starts again. Check-ins with me are daily while any agent is onboarding, weekly while any is developing, otherwise monthly.

**Hooks.**
- `pii_guard`: blocks phone numbers, street addresses, email addresses and keys in any file write and in any git commit.
- `stop_checks`: the session cannot finish while a customer-facing draft has no current compliance and brand check.
- `compliance_scope`: the compliance agent reads only its own folder and the draft under check. It can search the web only on the EU AI Act Service Desk, and only while research is switched on.
- `session_start` opens every session with the team status and the check-in. `config_change` logs edits to skills, rules, agents and settings.

## Models

Each job runs on the model its difficulty needs: Opus 5.5 for complex projects, agents and coding, Sonnet 5.5 for writing and daily tasks, Haiku 5.5 for yes or no and classification. Models are pinned by exact ID, so an upgrade is a deliberate change and the orchestrator treats it as a new hire. If a model stops working, the job stops, the orchestrator alerts me, and every job on that model is on hold until I pick the replacement. Nothing switches models on its own.

## Telegram

I can talk to Work from my phone. A private Telegram bot connects to a running Claude Code session through Claude Code's Telegram channel (start it with `claude --channels plugin:telegram@claude-plugins-official`). Only my paired Telegram account gets through.

From Telegram I can chat, ask for status, answer questions, approve tool prompts and record 1:1 results. Anything that leaves Work (send, post, book, pay, sign, delete) is still approved at the laptop, as a yes to the exact text. Telegram gets short summaries and file paths, never draft text, data or anything private.

The orchestrator raises alerts: a BLOCK, an approval waiting, a 1:1 due, or the weekly report, each as a fixed sentence with the skill and a file path. In a channel session, Claude relays them to Telegram. Otherwise they wait in `orchestrator/notifications.md`. Work itself has no network access and holds no Telegram token: the channel plugin keeps it. The same alert goes out once a day at most, there is a cap of 10 a day (a BLOCK always goes through), and `"notify": false` in `orchestrator/config.json` turns alerts off.

## Structure

```
Work/
  CLAUDE.md              a short map: area, context file, agents
  .claude/agents/        the team, one file per agent
  .claude/skills/        job skills the agents preload, plus one-on-one and skill-interview
  .claude/rules/         house rules for every area, and how corrections become rules
  .claude/hooks/         personal-data guard, check gate, compliance scope, session start
  .claude/settings.json  one set of permissions and hooks for all of Work
  orchestrator/          hq.py, trust and team rules, personnel files, team.md
  company/               strategy, tone of voice, visual guidelines (read, never edited)
  checks/                compliance, brand, strategy-fit
  B2C Marketing/         strategy, copy, segments, design
  B2B Marketing/         strategy, product-positioning, demand-generation, content-nurturing (DRAFT)
  Data Analysis/
    reporting/             reports, alerts, test calendar
    crm-experiment-recap/  weekly Braze test recap, tested blind on five cases
  demo/                  seeded generators for the synthetic data
  ML Learning/
```

Each agent folder keeps its own CLAUDE.md, memory.md, data/ and drafts/. The orchestrator fingerprints each agent file with its preloaded skills and rules, so any edit makes the next run a review.

## Why it is cheap to run

- The orchestrator is plain Python with no model calls. Deciding whether a run needs a review costs no tokens.
- Reviews are the expensive part, and they only run when a skill is due.
- Calculations and checks run as scripts. The model writes and judges.
- Maps stay short and point to context, so Claude only reads what a job needs.

## Run it

Open this folder in Claude Code and ask for a job in plain English, or:

```
python3 orchestrator/hq.py status            # every agent and skill: level, reviewer, next 1:1
python3 orchestrator/hq.py route "<request>" # which agents, in which order
python3 orchestrator/hq.py capacity          # room for another test?
python3 orchestrator/hq.py checkin           # what the next check-in covers
python3 orchestrator/selftest.py             # the orchestrator's own tests
```

## Credits

Skills are Anthropic's open format for Claude. The one-folder HQ with a short map and a skill per job follows Brooke Wright's Claude HQ approach. The orchestrator and its trust rules are my own.

All data in this repo is synthetic.
