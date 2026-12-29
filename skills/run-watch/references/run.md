# Portable workflow

On macOS and Linux, follow [automatic runtime setup](runtime.md). Set S to the absolute skill directory. Run sh "$S/scripts/python.sh" "$S/scripts/run.py" followed by one command below. Use Portly where required by host instructions, otherwise invoke directly. No external Python dependencies for collection or rendering.

- For a live test, create a private temporary directory and export RUN_WATCH_TEST_DIR with its absolute path for every command in that test. Use the current timestamp with offset as --end for the last 24 hours. Follow daily research with free routes only, then use test FILE. No live history, paid access or delivery operations. Never set this variable for real editions.
- For explicit skill doctor also follow [connection checks](delivery.md). Offline doctor checks bundled assets, output path, local settings and curl availability. Only for live collection with Treg enabled, check CLI first, then MCP if needed as described in [Treg](treg.md).
- demo renders the bundled 22 items for provided mode or illustrative sections for other profiles offline without a recipient.
- init creates daily/, weekly/ and .data/watch.sqlite3 under the profile output. Live commands also initialize it. The device budget ledger remains separate.
- collect fetches daily feeds once and prints a summary. Default cutoff is the latest 18:00 local time. Each window excludes the previous day’s cutoff and includes this one, even across daylight saving changes. For delayed runs use --end with the original ISO cutoff including offset. Retry incomplete feeds with --retry and the same cutoff. Use candidates --end END for the stored stories. Treat missing days as gaps. Backfill a missed day separately using its own cutoff when possible.
- For daily web and social research, use supplement FILE with a local JSON object containing profile, end, items and optional total treg_cost_microusd for the collection. Each item needs title, url, source, date with offset, date_kind and source_type. Optional topic, author, language, image_url, description, summary and related_sources. Use public metadata only. Never persist full pages, transcripts or credentials. Pass the same end throughout. Save relevant items even when omitted from the daily email.
- Weekly uses candidates --weekly --end END after Sunday’s daily collection. No new network calls. Check the seven collection statuses, report gaps and synthesize only available evidence. Already published daily URLs are eligible for weekly analysis. If no material qualifies, report the gap. Never invent missing articles.
- render FILE takes the issue JSON with local images beside it. Archives daily/YYYY-MM-DD or weekly/YYYY-Www using ISO week years, in Markdown and standalone HTML. Each edition is immutable. Use test FILE to preview revisions outside the archive. Add --eml NEW_PATH only for explicit mail export or approved delivery. Verify headlines, dates and links. Keep input drafts in a private scratch folder outside the archive.
- history lists URLs confirmed sent, including legacy published.json records. No command sends mail. Only within a separately authorized delivery flow, reserve ID --provider NAME --verified-sender ADDRESS following [the host check](delivery.md) before sending. Pending or confirmed attempts block repeats. After verified success use record ID --message-id VALUE. For definite rejection use failed ID --error REASON without sensitive information. For uncertain results leave pending and reconcile with the provider before retrying.

## Issue input

Prepare issue.json and public thumbnails in a private scratch folder. Required keys:

- window_end is the ISO timestamp from the candidates end field, including offset. Use the same cutoff for every network. Required except demo.
- weekly is a boolean, default false. date is the French edition date in the profile time zone. headline is the editorial title. preview is the hidden inbox summary. Subjects and sender are read from profile settings.
- stories is a list of eight-element arrays in this order: French topic, headline, summary, bullet list, local thumbnail filename, publisher with optional platform, empty string for legacy label, original HTTPS URL. Use two or three bullets and PNG/JPEG for detailed stories. Otherwise use [] and an empty filename. Only the title links out. Never add HTML.
- timestamps maps each exact URL to date and date_kind as specified in references/scoring.md. Use example=true only for illustrative demo entries without a date.
- ratings follows stories in identical order. Use points, short, reason and optional urgent per references/scoring.md. Explain real impact, avoid filler and record why exclusions were made. Do not force all topics into a real issue.


Compare examples/demo.json for the shape. Live items must have verified dates. Do not reuse illustrative entries. Run scripts/check-render.py and scripts/check-budget.py offline after changes. Review approved template differences before updating its test fingerprint.
