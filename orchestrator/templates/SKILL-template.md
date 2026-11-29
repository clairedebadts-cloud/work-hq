---
name: skill-name
model: claude-sonnet-5-5  # by difficulty: claude-opus-5-5 (complex, agents, coding), claude-sonnet-5-5 (writing, daily), claude-haiku-5-5 (yes/no, classification)
description: One line. What the job is and when to use it. Claude reads this line to decide whether to open the skill, so make it specific.
---

Paths below are relative to this project folder: Work/<Area>/<project>/.

## The job
The outcome in one or two sentences.

## Why it matters
Who reads it and what decision it feeds.

## What finished looks like
The exact output: format, length, where it is saved, what it is named.

## Steps
1. ...

## Rules
- Always ...
- Never ...
- Mistakes I always fix: ...
- Rules promoted from approved corrections go here, each ending with "(from correction, <date>)".

## What a good result looks like
The checklist the work is graded against, one checkable line each. The orchestrator's 1:1 reviews use this list. Start each line with "Must:", "Never:" or "Judgement:". A failed "Never:" line is a BLOCK (output held). Any other failed line is a FLAG (reported with a suggested fix, never silently rewritten).
- Must: ...
- Never: ...

## When to stop
Check against the list above up to three times. If it still fails, show me anyway and say which lines failed.

## Toolbox
Templates, examples and scripts in this folder. Reuse them; don't rebuild them.
