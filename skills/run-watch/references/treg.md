# Treg collection

Read-only routing is also available for explicit skill doctor. Search only for daily research, collection and live tests. Keep the same profile and environment throughout. If declined, set RUN_WATCH_NO_TREG=1 and skip all Treg probes. Never probe for weekly, demo, setup or offline doctor.

1. Use the shared Treg skill and only the native CLI through [the launcher](../scripts/treg.sh). Run `sh scripts/python.sh scripts/treg-route.py` from the skill folder. Add `--scheduled` only for scheduled runs. Use the Windows equivalents in [runtime](runtime.md) on Windows.
2. For cli, use the commands below. If authentication is lost, continue with public sources. Never retry a potentially billed call before verifying the outcome.
3. For public or disabled continue with public feeds, web pages and captions. Do not pause, prompt, install, sign in, modify accounts or send notifications. For public only, retain the script’s French tip if present and put it once as the very last paragraph of the scheduled task chat, after all results including on quiet days. Keep it out of all newsletter fields, files and email. No tip when disabled or connected.

## CLI commands

1. Check `sh scripts/treg.sh balance --json`. Convert micro-USD to USD by dividing by 1,000,000 before using the budget ledger.
2. Discover with `sh scripts/treg.sh catalog search "reddit search posts"` and inspect with `sh scripts/treg.sh catalog get treg.reddit.search.posts`. Repeat per source.
3. Use `sh scripts/treg.sh call ENDPOINT_ID:free` with the documented method and parameters (`--query key=value` or `--data @FILE`). Verify the route and daily availability first. Report failures without switching transports.

Check balance and daily counters, and run sh scripts/python.sh scripts/budget.py status BALANCE_USD. Use paid routes only on the designated ledger device when local paid mode is explicitly enabled. If balance is below 0.25 USD flag it for the reader in the run result and next authorized email. Never recharge. On ledger error, missing balance, unknown costs or another device use free calls only.

Append :free to each confirmed free endpoint ID in the [coverage checklist](treg-coverage.md). Only for broad technology discovery, target 8 X, 6 Reddit, 4 LinkedIn, 4 YouTube, 2 Instagram, 2 TikTok, 3 web news, 3 web searches and up to 6 article extractions per collection. Rotate topics, try other queries when stale and avoid duplicate calls. Do not spend merely to fill a target. Prefer official public feeds, direct pages and public captions. If needed, use youtube-transcript-api through uv in a bounded job (use Portly if required by the host). Verify transcripts and names before summarizing.

Never use a metered route in test mode. For a useful gap in a live daily collection only, select a metered provider with a known upper bound. Never drop :free automatically. Before each paid call, use sh scripts/python.sh scripts/budget.py reserve BALANCE_USD UNIQUE_ID CAP_USD with fresh available balance. Pass the actual reservation values to the CLI call with `--header "Idempotency-Key: UNIQUE_ID" --header "X-Treg-Route-Max-Cost: CAP_USD"`. Skip paid calls unless both protections are supported. Never exceed the reservation or bypass a refusal. On a timeout reuse the same key and retain the reservation. After receiving the actual cost use sh scripts/python.sh scripts/budget.py settle NEW_BALANCE_USD UNIQUE_ID ACTUAL_USD. The local monthly cap is 2 USD per Paris calendar month for this workflow. Confirm any discrepancies before further spending. Report both spend and remaining credit.
