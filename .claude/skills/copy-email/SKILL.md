---
name: copy-email
description: Writes a campaign email or push notification for a confirmed segment, from ranked past texts and the test calendar. Preloaded by the copy agent.
---

Paths are relative to `B2C Marketing/copy/`.

## Steps
1. Read the segment summary the orchestrator gives you (counts, consent share). If no segment was confirmed, stop and say so.
2. Run `python3 scripts/rank_past_texts.py --segment <segment> --channel <channel>`. Learn from the top texts (conversions first, then opens without bots, then clicks). Name the two you learned from and why. Ignore texts marked "too few deliveries".
3. If the request belongs to a test, run `python3 scripts/rank_past_texts.py --test <id>` and write exactly that many variants. Otherwise write one version and one alternative subject.
4. Write the English master. Note that DE, FR and NL versions follow after approval.
5. Save to `drafts/<date>-<segment>-<channel>.md` with: segment, channel, test (if any), subject or title, preheader, body, call to action, alt text for any image, unsubscribe line (email), and "Learned from: T08, T05".

## What a good result looks like
- Never: fake urgency, discounts above 20%, shaming, promised results, personal data or customer IDs in the text.
- Must: email subject at most 45 characters; push title at most 30, body at most 90. Count them and write the counts in the draft.
- Must: one call to action, an unsubscribe line in every email, alt text for every image.
- Must: product names exactly as in company/abbreviations.md and tone-of-voice.md.
- Judgement: calm, warm, "you" first. It sounds like the best past texts, not like the worst.
