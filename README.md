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

## Models

Each job runs on the model its difficulty needs: Opus 5.5 for complex projects, agents and coding, Sonnet 5.5 for writing and daily tasks, Haiku 5.5 for yes or no and classification. Models are pinned by exact ID, so an upgrade is a deliberate change and the orchestrator treats it as a new hire. If a model stops working, the job stops, the orchestrator alerts me, and every job on that model is on hold until I pick the replacement. Nothing switches models on its own.

## Telegram

I can talk to Work from my phone. A private Telegram bot connects to a running Claude Code session through Claude Code's Telegram channel (start it with `claude --channels plugin:telegram@claude-plugins-official`). Only my paired Telegram account gets through.

From Telegram I can chat, ask for status, answer questions, approve tool prompts and record 1:1 results. Anything that leaves Work (send, post, book, pay, sign, delete) is still approved at the laptop, as a yes to the exact text. Telegram gets short summaries and file paths, never draft text, data or anything private.

The orchestrator raises alerts: a BLOCK, an approval waiting, a 1:1 due, or the weekly report, each as a fixed sentence with the skill and a file path. In a channel session, Claude relays them to Telegram. Otherwise they wait in `orchestrator/notifications.md`. Work itself has no network access and holds no Telegram token: the channel plugin keeps it. The same alert goes out once a day at most, there is a cap of 10 a day (a BLOCK always goes through), and `"notify": false` in `orchestrator/config.json` turns alerts off.

## Structure

```
Work/
  CLAUDE.md              a short map: area, context file, skills
  .claude/rules/         house rules for every area, and how corrections become rules
  .claude/settings.json  one set of permissions for all of Work
  .claude/skills/        one-on-one (the orchestrator around each job), skill-interview
  orchestrator/          hq.py, trust rules, one personnel file per skill, 1:1 log
  Data Analysis/
    crm-experiment-recap/  weekly Braze test recap, tested blind on five cases
  B2C Marketing/
  B2B Marketing/
  ML Learning/
```

Each project keeps its own CLAUDE.md, skills and test set. The orchestrator finds every skill under Work, and uses each project's blind-graded test set (`/run-tests`) as the 1:1 review.

## Why it is cheap to run

- The orchestrator is plain Python with no model calls. Deciding whether a run needs a review costs no tokens.
- Reviews are the expensive part, and they only run when a skill is due.
- Calculations and checks run as scripts. The model writes and judges.
- Maps stay short and point to context, so Claude only reads what a job needs.

## Run it

Open this folder in Claude Code and ask for a job in plain English, or:

```
python3 orchestrator/hq.py skills    # what it manages
python3 orchestrator/hq.py status    # trust level and next 1:1 per skill
python3 orchestrator/hq.py report    # summary in orchestrator/report.md
```

## Credits

Skills are Anthropic's open format for Claude. The one-folder HQ with a short map and a skill per job follows Brooke Wright's Claude HQ approach. The orchestrator and its trust rules are my own.

All data in this repo is synthetic.
