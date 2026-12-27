# Treg collection

Use paths relative to this skill. If the Treg connector is unavailable, skip this phase, use public web sources and disclose reduced coverage.

Read the Treg skill if installed, check balance and daily counters, and run scripts/budget.py status BALANCE_USD. Use paid routes only on the designated ledger device when local paid mode is explicitly enabled. If balance is below 0.25 USD flag it for Yanis in the run result and next authorized email. Never recharge. On ledger error, missing balance, unknown costs or another device use free calls only.

Use Treg MCP catalog_search and catalog_get then call the exact :free routes in references/treg-coverage.md. Target 8 X, 6 Reddit, 4 LinkedIn, 4 YouTube, 2 Instagram, 2 TikTok, 3 web news, 3 web searches and up to 6 article extractions per collection. Rotate topics, try other queries when stale and avoid duplicate calls. Do not spend merely to fill a target. Prefer official public feeds, direct pages and public captions. If needed, use youtube-transcript-api through uv in a bounded Portly job. Verify transcripts and names before summarizing.

For a useful gap only, select a metered provider with a known upper bound. Never drop :free automatically. Before each paid call, use scripts/budget.py reserve BALANCE_USD UNIQUE_ID CAP_USD with fresh available balance. Set the same idempotency_key and max_cost_usd on the MCP call. Never exceed the reservation or bypass a refusal. On a timeout reuse the same key and retain the reservation. After receiving the actual cost use scripts/budget.py settle NEW_BALANCE_USD UNIQUE_ID ACTUAL_USD. The local monthly cap is 2 USD per Paris calendar month for this workflow. Confirm any discrepancies before further spending. Report both spend and remaining credit.
