# GDPR and consent for marketing (summary)

Summary for a demo with a fictional company. Not legal advice. Anything this file does not settle is complex and goes to the human.

## Email and push
- Marketing email needs prior consent (ePrivacy Directive, Art. 13; in Germany also UWG section 7). A narrow exception exists for existing customers and similar products when they can opt out easily, every time. In the demo data, `email_consent = yes` is the basis to use.
- Push notifications need the person's opt-in on the device and in the app: `push_opt_in = yes`.
- Every marketing email has a clear, free way to unsubscribe.

## GDPR principles that apply to campaigns
- Lawful basis (Art. 6): consent (6(1)(a)) or, for some customer messages, legitimate interest (6(1)(f)), which must be weighed and documented.
- Data minimisation (Art. 5(1)(c)): use only the data the campaign needs.
- Transparency (Arts. 13 and 14): profiling and segmentation must be covered by the privacy notice.
- Right to object to direct marketing (Art. 21(2) and (3)): it is absolute; stop at once.
- No personal data in drafts, prompts or files that leave the system.

## Sources
- Regulation (EU) 2016/679 (GDPR), eur-lex.europa.eu
- Directive 2002/58/EC (ePrivacy), eur-lex.europa.eu
