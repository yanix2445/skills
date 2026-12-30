# rss-feeds — Complete Guide and Integration Reference

`rss-feeds` is an async HTTP/2 CLI and Python module stored in Echo (`~/Developer/Echo/projects/cli-tools/output/rss_feeds.py`) and linked globally at `~/.local/bin/rss-feeds`. It normalizes **RSS (0.9x, 1.0/RDF, 2.0)**, **Atom (0.3, 1.0)** and **JSON Feed (1.0, 1.1)** sources using `uv` (PEP 723), `httpx[http2]`, `feedparser`, `trafilatura`, `orjson`, `rich` and stdlib `sqlite3` (WAL mode).

---

## 1. Mental Model: Token-Efficient Tech Watch & State Safety

- **Two-step read for AI agents**: many RSS feeds only ship a 1–2 sentence teaser, while fetching full webpages for 30 articles wastes bandwidth and prompt tokens. Scan lightweight headlines first (`rss-feeds -t secu --max 15 --llm`), pick the 1–3 relevant URLs, then call `rss-feeds extract <url> --llm --max-chars 6000` on those URLs only.
- **Explicit `--new` deduplication**: ordinary reads (`rss-feeds` without `--new`) never mark articles as seen. Only `--new` filters out previously seen SHA-256 entry UIDs and records the newly emitted ones in `~/.local/state/rss-feeds/state.db`. Pass `--new --dry-run` whenever testing an automation so you do not consume unseen items.
- **HTTP `304 Not Modified` conditional cache**: `rss-feeds` persists `ETag`, `Last-Modified` and the last raw feed payload in SQLite. When an upstream server returns `304`, `rss-feeds` parses the cached payload locally in milliseconds (`from_cache: true`) so post-fetch filters (`--from`, `--to`, `--search`, `--new`) still work with zero redundant downloads.
- **RSS feed depth**: standard live RSS/Atom endpoints usually expose only a publisher's latest 20–50 items. Historical date ranges (`--from "22/06/2022 10:22" --to "22/08/2022 12:00"`) work against any feed payload that reaches back that far, and return `count: 0` when the upstream XML no longer carries older posts.

---

## 2. Every CLI Command and Flag

```bash
# 1. Fetch saved feeds or ad-hoc URLs (HTML homepages auto-discover RSS/Atom links)
rss-feeds                                      # Interactive Rich table (JSON when piped)
rss-feeds --per-feed 3 --max 15 --llm          # Balanced compact scan for AI agents
rss-feeds https://www.it-connect.fr/feed/ --max 5 --llm
rss-feeds https://jvns.ca --max 3 --llm        # Autodiscovers https://jvns.ca/atom.xml

# 2. Topic, keyword and incremental deduplication filters
rss-feeds -t secu -q "CVE" --max 10 --llm
rss-feeds --new -t secu --max 10 --llm         # Only unseen items, then marks them seen
rss-feeds --new --dry-run -t secu --llm        # Preview unseen items without marking seen

# 3. Explicit time & date windows (always sorted newest to oldest)
#    - Relative "time ago" windows require mn, h or J (order-independent):
rss-feeds --since 45mn --max 10 --llm
rss-feeds --from 10mn --to 45mn --max 10 --llm # Posted between 10 min ago and 45 min ago
rss-feeds --from 2h --to 6h --max 10 --llm     # Posted between 2h ago and 6h ago
rss-feeds --from 2J --to 7J --max 15 --llm     # Posted between 2 days ago and 7 days ago

#    - Local DST-aware clock & calendar windows require ':' or '/':
rss-feeds --from 10:00 --to 22:00 --max 10 --llm
rss-feeds --from 22/12 --to 30/12 --max 15 --llm
rss-feeds --from "22/12 10:00" --to "30/12 23:00" --max 20 --llm
rss-feeds --from "22/06/2022 10:22" --to "22/08/2022 12:00" --max 25 --json

# 4. Full webpage Markdown extraction (Trafilatura)
rss-feeds extract https://www.cert.cyber.gouv.fr/actualite/CERTFR-2026-ACT-053/ --llm
rss-feeds extract https://example.com/article --max-chars 6000 --json
rss-feeds --new -t secu --max 3 --full --max-chars 4000 --llm

# 5. Saved feeds registry (~/.config/rss-feeds/feeds.json) & OPML 2.0
rss-feeds list --llm
rss-feeds list -t secu --json
rss-feeds add https://www.it-connect.fr/feed/ -t sysadmin,secu --llm
rss-feeds export -o subscriptions.opml
rss-feeds import subscriptions.opml --llm      # Maps OPML folders to tags
rss-feeds remove "IT-Connect" --llm            # Ask user before removing feeds

# 6. SQLite state inspection & reset (~/.local/state/rss-feeds/state.db)
rss-feeds state --llm
rss-feeds state reset --older-than 30J --llm   # Ask user before resetting state
```

Time-bound validation rules:
- Bare integers such as `--from 22` fail with exit code `1` (units `mn`/`h`/`J` or separators `:`/`/` are mandatory).
- Date-only `--to` bounds (`--to 30/12`, `--to 22/08/2022`, `--to 2026-12-30`) expand inclusively to `23:59:59` in the target date's local DST offset (`CET` vs `CEST`).
- `--since` cannot be combined with `--from` or `--to` in the same command.

If a subprocess runs with a stripped `PATH` (`cron`, `launchd`, GUI runner), invoke `~/.local/bin/rss-feeds` with `PATH="/opt/homebrew/bin:$HOME/.local/bin:/usr/bin:/bin"` and `UV_OFFLINE=1`. To isolate a dedicated automation from the user's personal registry or seen-history, set `RSS_FEEDS_CONFIG=/path/to/feeds.json` and `RSS_FEEDS_STATE_DB=/path/to/state.db`.

---

## 3. Output Contracts

### A. `--llm` Grammar (for AI Agents & Prompts)

Headline scan (`fetch --llm` without `--full`):

```text
articles=2 feeds_ok=1/1 marked_seen=2
- [CERT-FR] 2026-12-30 00:00 | Multiples vulnérabilités dans Meteor | https://www.cert.cyber.gouv.fr/avis/CERTFR-2026-AVI-1758/
  De multiples vulnérabilités ont été découvertes dans Meteor. Elles permettent à un attaquant de provoquer une exécution de code arbitraire à distance...
```

Single-article extraction (`extract <url> --llm`):

```markdown
# Bulletin d'actualité du CERT-FR
url: https://www.cert.cyber.gouv.fr/actualite/CERTFR-2026-ACT-053/ | date: 2024-04-08 | site: cert.cyber.gouv.fr | words: 412

Objet : Evolution des publications vulnérabilités du CERT-FR
...
```

### B. `--json` Schema (for Scripts, Pipes & Apps)

`fetch --json` (also selected automatically whenever `stdout` is piped):

```json
{
  "fetched_at": "2026-12-30T22:00:03Z",
  "count": 1,
  "only_new": true,
  "dry_run": false,
  "full": true,
  "time_window": {
    "from_at": "2026-12-21T23:00:00Z",
    "to_at": "2026-12-30T22:59:59Z",
    "from_ts": 1797894000,
    "to_ts": 1798671599
  },
  "marked_seen": 1,
  "feeds": [
    {
      "feed_name": "CERT-FR",
      "feed_url": "https://cert.cyber.gouv.fr/feed/",
      "feed_type": "rss",
      "ok": true,
      "http_status": 304,
      "from_cache": true,
      "fetched_entries": 40,
      "error": null
    }
  ],
  "articles": [
    {
      "uid": "ef88874337083bac36df610cafd47d1e",
      "feed_name": "CERT-FR",
      "feed_url": "https://cert.cyber.gouv.fr/feed/",
      "feed_tags": ["france", "secu"],
      "title": "Multiples vulnérabilités dans les produits Systancia (30 décembre 2026)",
      "url": "https://www.cert.cyber.gouv.fr/avis/CERTFR-2026-AVI-1757/",
      "published_at": "2026-12-30T00:00:00Z",
      "published_ts": 1798588800,
      "author": null,
      "categories": [],
      "summary": "De multiples vulnérabilités ont été découvertes dans les produits Systancia...",
      "content_markdown": "# Avis du CERT-FR\n\n...",
      "content_source": "web"
    }
  ]
}
```

Field notes:
- `time_window`: `null` when unfiltered; otherwise resolved UTC bounds (`from_at`, `to_at`, `from_ts`, `to_ts`).
- `feeds[*].feed_type`: `"rss"`, `"atom"`, `"rdf"`, `"json_feed"`, or `"unknown"`.
- `articles[*].summary`: HTML-stripped plain text capped at `360` characters.
- `articles[*].content_markdown` & `content_source` (`"web"` when scraped from the article URL, `"feed"` when fallen back to embedded RSS/Atom HTML): present only when `--full` is requested.
- `extract <url> --json` emits `{ "url", "final_url", "extracted_at", "title", "sitename", "author", "date", "language", "description", "char_count", "word_count", "content_markdown" }`.
- On fatal CLI/HTTP errors in non-TTY or `--json` mode, emits `{"error": "...", "type": "..."}` and exits with code `1`.

---

## 4. Integration Recipes

### A. Shell / `jq` Scheduled Digest

```bash
UV_OFFLINE=1 ~/.local/bin/rss-feeds --new -t secu --max 10 | jq -r '
  select(.count > 0) | .articles[] | "- [\(.feed_name)] \(.title) (\(.url))"
'
```

### B. Direct Python Import (`fetch_feeds`, `extract_article`)

Run inside an environment with `httpx[http2]`, `feedparser`, `trafilatura`, `orjson` and `rich` (or via `uv run`):

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Developer/Echo/projects/cli-tools/output"))
from rss_feeds import async_extract_article, async_fetch_feeds, extract_article, fetch_feeds

digest = fetch_feeds(
    tags=["secu"],
    from_spec="10mn",
    to_spec="6h",
    only_new=True,
    limit=5,
)
if digest["articles"]:
    first_url = digest["articles"][0]["url"]
    article = extract_article(first_url, max_chars=6000)
    print(article["title"], article["word_count"])
```

### C. TypeScript / Node.js Subprocess

```typescript
import { execFile } from "node:child_process";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);

export async function fetchNewSecurityArticles(max = 10) {
  const { stdout } = await execFileAsync(
    `${process.env.HOME}/.local/bin/rss-feeds`,
    ["--new", "-t", "secu", "--max", String(max), "--json"],
    {
      env: {
        ...process.env,
        UV_OFFLINE: "1",
        PATH: `/opt/homebrew/bin:${process.env.HOME}/.local/bin:/usr/bin:/bin`,
      },
    },
  );
  return JSON.parse(stdout);
}
```

---

## 5. Restoring on a Fresh Mac

```bash
brew install uv
chmod +x ~/Developer/Echo/projects/cli-tools/output/rss_feeds.py
mkdir -p ~/.local/bin
ln -sfn ~/Developer/Echo/projects/cli-tools/output/rss_feeds.py ~/.local/bin/rss-feeds
```
