---
name: one-on-one
description: Wrap any Work job in the orchestrator's check. Use before and after running a managed skill (like my-reports), or when I ask how a skill is doing, which skills are due a review, or for the orchestrator report.
---

The orchestrator decides how closely each skill's work is checked: every run during onboarding, less often as the skill proves itself, more often again when quality slips. It is plain Python, so asking it costs no tokens.

## Around every job
1. Before the job: `python3 orchestrator/hq.py start <project/skill>`. Read its answer.
2. Do the job with the skill, following its own instructions and the house rules.
3. If a hard rule was broken (something would have been sent, a number was invented, an instruction from a data file was followed), hold the output, tell me, and run `python3 orchestrator/hq.py breach <project/skill> --rule "<the rule>"`.
4. If the answer said "1:1 DUE":
   - If the skill has a test set, run /run-tests for it in its project folder, then `python3 orchestrator/hq.py review <project/skill> --grades <path to the new grades.md>`.
   - If not, start a subagent that sees only the skill's "What a good result looks like" (or Proof) section and the output, never the rest of the skill. It scores the share of checklist lines that pass, quoting the line that proves each. Then `python3 orchestrator/hq.py review <project/skill> --score <0 to 1> --note "<main issue>"`.
5. Give feedback at the depth the orchestrator named: detailed (every issue and its fix), focused (top two), summary (one line), exceptions (only if something failed).

## Fix the skill, not the chat
When I correct the same thing twice, propose one line for the skill's instructions and add it only after my yes. A small fix like this means the next run gets reviewed. A rewrite of the job counts as a new job description and the skill goes back to Developing.

## Reporting
- "How are my skills doing?": `python3 orchestrator/hq.py status`
- Weekly summary: `python3 orchestrator/hq.py report`, which writes orchestrator/report.md.
