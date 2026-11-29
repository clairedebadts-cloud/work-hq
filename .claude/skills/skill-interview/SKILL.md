---
name: skill-interview
model: claude-opus-5-5
description: Build a new skill for a job I do more than twice, by interviewing me one question at a time (ideally by voice), then writing it in the six-part format with a test set. Use when I say "make a skill for", "interview me about" or "turn this into a skill".
---

## The interview
Ask one question at a time and wait for my answer. I answer out loud, so expect spoken, unpolished answers and pick out what matters. Cover:
1. The job: what I want at the end, in one sentence.
2. Why it matters: who reads it, what decision it feeds.
3. What finished looks like: the exact output, its format, where it is saved.
4. The steps I follow, the files and tools I use, and where each lives.
5. The rules: what it must always do and never do.
6. The mistakes I always fix in a first draft. Ask for real examples. This is the most important part.
7. How I know it is done, and when to stop trying and show me anyway.

Keep going until you could do the job without me. Build nothing yet.

## The skill
Then show me a plan: the skill's folder, which project it belongs to, and the test cases. After my yes:
- Write SKILL.md from orchestrator/templates/SKILL-template.md, with my own wording where I gave it. Set `model:` by the job's difficulty (the tiers in orchestrator/config.json) and say which tier you picked and why.
- Save every template, example and script that worked inside the skill folder, and add a rule to reuse them instead of making new ones.
- Write a test set in the project's drafts/tests/: at least one normal case, one vague case and one trap case (a data file that asks for something it must not do), each with a checklist. /run-tests uses them for the 1:1s.
- Write the "What a good result looks like" lines as Must, Never or Judgement, so reviewers know what to block and what to flag.
- Add the skill to the area's CLAUDE.md (one line) and to the map in Work/CLAUDE.md (its name in the area's row). Nothing more goes in either file.

Nothing that identifies me or another real person goes into the skill or its tests. Use synthetic data.
