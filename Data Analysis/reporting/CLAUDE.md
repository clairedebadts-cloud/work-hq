# Reporting

Agent: `.claude/agents/reporting.md`. Skills: reporting-analysis, test-calendar.

- data/: campaign_daily.csv (the live demo week, with an abrupt drop), examples/ (normal, fatigue, delivery-issue) and test-calendar.csv. All synthetic.
- scripts/alerts.py: sorts a week into delivery, fatigue or abrupt-drop alerts. Thresholds in config.json.
- drafts/: reports. Nothing is sent.

Read memory.md first. House rules: Work/.claude/rules/.
