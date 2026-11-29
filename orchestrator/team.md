# The team at work: four scenarios

Planlicht is a fictional SaaS planning app. All data is synthetic. In every scenario nothing is sent: the result comes back to me as drafts with flags and open questions.

## 1. A campaign email for lapsed customers
Request: "Write next week's campaign email for customers who haven't ordered in 90 days."
1. `hq.py route` gives segments, copy, compliance, brand.
2. **segments** runs `segments.py` and returns the lapsed segment: count, consent share, file of customer IDs. I confirm the segment.
3. **copy** ranks past texts with `rank_past_texts.py` (conversions first, opens without bots, unique clicks), reads the test calendar for the number of variants, and drafts the email in its drafts/.
4. **compliance** checks consent, unsubscribe, accessibility and AI Act transparency. **brand** checks tone, format and logos. The orchestrator records both with `hq.py check`.
5. I get the draft, every BLOCK and FLAG, and the open questions.

## 2. The weekly report and an abrupt drop
Request: "Weekly report."
1. **reporting** loads the week, logs its cleaning, runs `alerts.py` and drafts the report.
2. `alerts.py` sorts any problem into one of three alerts: a delivery problem (technical, I am alerted at once), a slow multi-week decline (fatigue: copy is asked for a fresh variant), or an abrupt drop of 5% or more in one week (alert, with the likely causes to check).
3. Weekly and monthly reports run on Sonnet, quarterly and yearly on Opus.

## 3. A new test idea
Request: "Test a new subject line for Plus customers."
1. **reporting** runs `hq.py capacity`: active tests against the limit and the token budget.
2. If there is room, the idea comes to me. Only after my OK does reporting add it to the test calendar, copy writes the variants, and compliance and brand check them.

## 4. A strategy update
Request: "Adjust the Q1 focus on push notifications."
1. **b2c-strategy** works in plan mode and returns a plan; the orchestrator saves it.
2. **strategy-fit** checks it against company/strategy.md, **compliance** against the rules.
3. I approve it fully, or it does not exist. Agents never change company/strategy.md.

## Who reviews whom
- Every agent starts in Onboarding: I review every run.
- The blind grader grades the same runs. After 5 grades in a row that match mine, the orchestrator takes over clear yes/no checks for that agent. Any disagreement hands review back to me.
- Check-ins: daily while any agent is in Onboarding, weekly while any is Developing, otherwise monthly.
