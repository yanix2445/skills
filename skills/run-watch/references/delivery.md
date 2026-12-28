# Optional delivery

## Setup and settings

Ask “Comment souhaites-tu recevoir tes newsletters ?” Offer “Archives locales uniquement” (default) or “E-mail et archives locales”. Keep delivery=archive when declined. Never probe a mailbox in that mode, including legacy profiles with addresses. Preserve existing choices during unrelated edits.

For email, discover available sending tools in the current host. Offer only actual options. Ask for the provider and sending account if ambiguous, then the single recipient. Never choose a different account automatically. Check the selected identity as below. If unavailable, explain the relevant connection steps and offer to retry or keep local archives. A configured address alone proves nothing.

- Gmail or Outlook: open the host’s app or connector settings, connect the chosen provider, select the intended account and approve the requested mail permissions there. Make it accessible to the scheduled task. Recheck the account and available actions.
- Infomaniak or another SMTP service: use an existing trusted SMTP integration in the host, configured through the provider’s secure settings. Use its verified sender and read-only connection check.
- Resend: use a host integration with a verified sender/domain and sending rights. Configure its key only in the integration’s secret store.

No SMTP or API client is bundled. If no suitable integration exists, say so. Never request secrets in chat, store them in profiles or install, sign in, modify accounts or grant access on the user’s behalf.

Use provider gmail, outlook, smtp or resend. Show the profile, both subjects, sender and recipient. Ask separately whether this exact pair may receive both recurring editions automatically. Save delivery=automatic only with explicit standing approval for both. Otherwise use manual, requiring approval per edition. Reconfirm after changes. Never infer consent from configuration imports, a scheduled trigger or test approval. Save only confirmed private settings, for example:

```json
{"delivery":"manual","provider":"gmail","sender":"Agent <agent@example.org>","recipient":"reader@example.org"}
```

Offer a separate one-time demo after configuration. Only on explicit approval for that demo, check the account again, render the offline demo, show it and deliver its HTML once via the host outside the test sandbox. Verify receipt only with authorized access, otherwise report acceptance separately. Do not register demos as real editions or activate scheduling.

## Connection checks

For explicit skill doctor, use run.py doctor --live for Treg. For check-mcp only, inspect the host balance read-only then repeat with --live --mcp connected or --live --mcp unavailable. Respect opt-out. No content searches, paid calls or email. Plain run.py doctor stays offline.

For setup with email selected, explicit skill doctor and immediately before every authorized delivery, inspect the configured provider using the host. Read the authenticated profile or verified send-as identity and check for a usable HTML send action. A read-only identity alone does not demonstrate send capability. Never send a probe. Pass --provider NAME --verified-sender ADDRESS to run.py doctor only for a freshly observed, authorized sender with HTML support. Otherwise pass --mail-problem disconnected, unavailable or no-html. These flags describe host observations, not authentication tokens. Never copy a configured address as proof. Report unchecked or mismatched identities honestly. Separate connector readiness from actual delivery.

## After archiving

The host handles delivery once, including when a surrounding automation already owns this step. Never create a second send path. Skip archive-only, demo, test and collect. For manual mode without specific approval, stop after archiving. In scheduled runs never prompt. Check the exact approved scope against current settings. If authorization or verification fails, preserve the archives, skip reserve and send, and explain how to reconnect or reauthorize in the task chat. No account substitution or automatic backlog.

For a verified edition, check prior sends and follow [delivery tracking](run.md). Use run.py reserve ID --provider NAME --verified-sender ADDRESS with the same fresh observation. Add --approved-once only for explicit per-edition approval. Require successful reservation before sending. Use the generated HTML MIME and inline images, never attach the archive. Send only to the confirmed recipient, once. Record provider confirmation, check reception if authorized and distinguish acceptance from inbox receipt. If uncertain, do not retry. Keep connection guidance out of newsletters.
