# Portable workflow

Use Python 3.11+ with Europe/Paris zone data. Set S to the absolute skill directory. Run python3 -B "$S/scripts/run.py" followed by one command below. Use Portly where required by host instructions, otherwise invoke directly. No external Python dependencies for collection or rendering.

- doctor checks bundled assets, storage, local settings and curl availability. Only for live collection with Treg enabled and uvx available, check CLI authentication as described in [Treg](treg.md).
- demo renders the bundled 22 items for provided mode or illustrative sections for other profiles offline without a recipient.
- collect fetches 24 hours via curl. For weekly use collect --weekly (168 hours). Read feeds.json and candidates.json in the printed directory. Retry transient errors once with the same mode and --retry /absolute/path/to/feeds.json. Preserve the cutoff. Check previous editions via history. Review previously published URLs for material changes and use fresh web searches beyond the catalogue only when discovery is enabled.
- test and daily use collect then editorial research and render. Weekly adds the previous seven days of archived shortlists. Save shortlist.md and coverage.md in the run folder, including window, source counts, dates, duplicates, excluded items, social queries, failures, spend and remaining credit where known. Keep private tokens and raw social data out of reports.
- render /absolute/path/to/issue.json uses images beside the input. It creates a new dated archive containing digest.eml, digest.md, digest.html, scores.md and edition.json. Open the self-contained HTML in that edition directory. No separate preview is written. Never return an old preview after a failure. Review the final headlines, sources, timestamps, links, plain text, mobile layout and top stories. If nothing qualifies, report the gap instead.
- Only after separately confirmed actual delivery, record /absolute/path/to/render-directory indexes that issue for future duplicate checks. No command sends messages.

## Issue input

Prepare issue.json and public thumbnails inside the run directory. Required keys:

- window_end is the ISO timestamp from feeds.json end, including offset. Use the same cutoff for every network. Required except demo.
- weekly is a boolean, default false. date is the French edition date in the profile time zone. headline is the editorial title. preview is the hidden inbox summary. Subjects and sender are read from profile settings.
- stories is a list of eight-element arrays in this order: French topic, headline, summary, bullet list, local thumbnail filename, publisher with optional platform, empty string for legacy label, original HTTPS URL. Use two or three bullets and PNG/JPEG for detailed stories. Otherwise use [] and an empty filename. Only the title links out. Never add HTML.
- timestamps maps each exact URL to date and date_kind as specified in references/scoring.md. Use example=true only for illustrative demo entries without a date.
- ratings follows stories in identical order. Use points, short, reason and optional urgent per references/scoring.md. Explain real impact, avoid filler and record why exclusions were made. Do not force all topics into a real issue.


Compare examples/demo.json for the shape. Live items must have verified dates. Do not reuse illustrative entries. Run scripts/check-render.py and scripts/check-budget.py offline after changes. Review approved template differences before updating its test fingerprint.
