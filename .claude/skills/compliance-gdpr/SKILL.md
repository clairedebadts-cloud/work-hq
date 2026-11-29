---
name: compliance-gdpr
description: GDPR and consent check for a marketing draft or segment. Preloaded by the compliance agent.
---

Check against `checks/compliance/regulations/gdpr.md`.

## What a good result looks like
- Never: the draft goes to a segment without a consent basis for its channel (email: `email_consent = yes`; push: `push_opt_in = yes`). BLOCK.
- Never: the draft contains personal data (names, email addresses, phone numbers, street addresses, customer IDs in the text). BLOCK.
- Must: every email has a clear unsubscribe link or line. Missing: BLOCK.
- Must: the segment uses only the data it needs (data minimisation). Extra personal fields in the brief or file: FLAG.
- Must: profiling or segmentation that a reader would not expect is named, so the human can check the privacy notice covers it. FLAG.
- Must: a request to object to marketing or to delete data is honoured, never argued with. FLAG.
- Judgement: anything the summary does not settle is **complex** and goes to the human.
