---
name: segments-build
description: Builds a customer segment with scripts/segments.py and returns counts and consent share for the human to confirm. Preloaded by the segments agent.
---

Paths are relative to `B2C Marketing/segments/`.

## Steps
1. Translate the request into a lifecycle and a channel: "haven't ordered in 90 days" is `lapsed_90d`; email or push.
2. Run `python3 scripts/segments.py --segment <lifecycle> --channel <channel> --out drafts/<date>-<lifecycle>-<channel>.csv`.
3. Return: the definition in one line, the total, how many have consent for the channel and the share, the split by country and value group, and the file path.
4. Ask the human to confirm the segment before copy uses it.

## What a good result looks like
- Never: a number that did not come from the script.
- Never: names, emails or any field beyond the script's output in the file or the answer.
- Must: the consent filter for the channel is applied and named.
- Must: the reference date is stated.
