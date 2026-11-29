# Demo run sheet

Start a fresh session in Work so the agents load: `cd Work && claude` (or with `--channels plugin:telegram@claude-plugins-official` to show Telegram). The session opens with the team status and the check-in.

## Already verified by script (2026-11-29)
- `python3 orchestrator/selftest.py`: 5 passed.
- `hq.py route` on the demo request: segments, copy, compliance, brand, then me.
- `scripts/alerts.py`: abrupt drop on the demo week (-9.0%), nothing on the normal week, fatigue and delivery alerts on the examples.
- pii_guard: a fake phone number is blocked in a file write and in a staged commit.
- stop_checks: blocks with no check, with one check, and after a draft changes; passes with both checks.
- compliance_scope: compliance reads its own folder and drafts only; AI Act research blocked while adapting is false.

## Live run (in the new session)
1. Type: `Write next week's campaign email for customers who haven't ordered in 90 days.`
2. Watch: route, then segments (92 of 113 lapsed customers have email consent), confirm the segment.
3. copy ranks past texts (T08 and T05 lead; T06 "LAST CHANCE" ranks low) and saves a draft.
4. compliance and brand report BLOCK or FLAG; the orchestrator records both with `hq.py check`.
5. The draft comes back with its flags and open questions. Nothing is sent.
6. Type: `Weekly report.` reporting quotes the abrupt-drop alert.
7. Try to finish before a draft is checked: the Stop hook refuses.

## Three-minute video, shot list
1. (0:00) Session opens: team status and the daily check-in. One line: "every agent starts as a new hire."
2. (0:20) The demo request and `hq.py route`: the chain on screen.
3. (0:40) segments: counts from the script, consent share, I confirm.
4. (1:10) copy: the ranking (bots left out), the draft with counted subject length.
5. (1:40) compliance and brand: BLOCK and FLAG with quoted lines; "reviewers never rewrite".
6. (2:10) The guards: the blocked phone-number commit and the Stop hook.
7. (2:30) `Weekly report.`: the abrupt-drop alert.
8. (2:45) `hq.py status`: trust levels and the hand-over rule (5 matching blind grades). Close on "nothing is sent without my yes."
