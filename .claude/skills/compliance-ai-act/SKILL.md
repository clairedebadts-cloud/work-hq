---
name: compliance-ai-act
description: AI Act transparency check for content made with AI, plus gated research on the EU AI Act Service Desk. Preloaded by the compliance agent.
---

Check against `checks/compliance/regulations/ai-act.md`.

## What a good result looks like
- Must: a chat, bot or assistant that talks to customers says it is an AI. Missing: FLAG.
- Must: AI-generated or AI-altered images of real people, places or events (deepfakes) are labelled as such. Missing: BLOCK.
- Must: AI-generated text published to inform the public on matters of public interest is disclosed, unless a human reviewed it and takes editorial responsibility. Marketing drafts here are reviewed by the human; say so in one line.
- Judgement: anything the summary does not settle is **complex** and goes to the human.

## Research
Only while `"adapting": true` in `checks/compliance/config.json`: search https://ai-act-service-desk.ec.europa.eu/en with `allowed_domains: ["ai-act-service-desk.ec.europa.eu"]`, nowhere else. Return what you found as a FLAG with the source link and the exact line you propose for regulations/ai-act.md. It is added only after the human's yes.
