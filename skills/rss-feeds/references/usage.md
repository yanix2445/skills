# rss-feeds (`v1.1.0`) — Complete Guide and Integration Reference

`rss-feeds` is an async HTTP/2 CLI and Python module stored in Echo (`~/Developer/Echo/projects/cli-tools/output/rss_feeds.py`) and linked globally at `~/.local/bin/rss-feeds`. It normalizes **RSS (0.9x, 1.0/RDF, 2.0)**, **Atom (0.3, 1.0)** and **JSON Feed (1.0, 1.1)** sources—including automatic URL conversion for **GitHub Releases**, **YouTube channels/playlists** and **Reddit subreddits**—using `uv` (PEP 723), `httpx[http2]`, `feedparser`, `trafilatura`, `orjson`, `rich` and stdlib `sqlite3` (WAL mode).

---

## 1. Mental Model & Tool Routing

- **Tool boundaries**:
  - `rss-feeds`: zero-token, zero-euro polling of recurring sources and public article Markdown extraction. It never invokes an LLM, sends email or writes into Echo notes on its own.
  - `find-docs` (`ctx7`): library/framework API documentation while coding.
  - `cra`: sites behind HTTP `403` anti-bot challenges, paywalls, logged-in sessions or pure client-side JS apps.
  - `treg`: paid/metered structured records when no RSS/Atom feed exists.
- **Named `--consumer` cursors (`-c / --consumer`)**:
  - Interactive chat checks should filter by time (`--since 24h`, `--from 10:00 --to 22:00`) **without `--new`** so scheduled jobs keep their unseen items.
  - Each scheduled job passes its own cursor name (`rss-feeds --new -c mail-matin`, `rss-feeds --new -c bilan-hebdo`). Cursors live side by side in SQLite (`PRIMARY KEY (consumer, entry_uid)`). If `articles=0`, an automation should terminate immediately with zero LLM calls and zero empty emails.
- **90-day local SQLite `articles_archive`**:
  - Busy publishers expose only 15–30 items in their live XML. Every saved-feed fetch automatically archives lightweight article metadata and cleaned summaries in `state.db` for 90 days (`RSS_FEEDS_RETENTION_DAYS`, bypass via `--no-archive`), so `--from 22/12 --to 30/12`, `-q` searches and weekly digests remain complete even after items roll off the remote XML.
- **Two-step token-saving read**:
  - Scan compact headlines first (`rss-feeds -t secu --max 15 --llm`), pick the 1–3 high-signal links, then call `rss-feeds extract <url> --llm --max-chars 6000` on those links only.

---

## 2. Every CLI Command and Flag

```bash
# 1. Fetch saved feeds (merges live HTTP/2 feed + 90-day SQLite archive) or ad-hoc URLs
rss-feeds                                      # Interactive Rich table (JSON when piped)
rss-feeds --per-feed 3 --max 15 --llm          # Balanced compact scan for AI agents
rss-feeds https://github.com/astral-sh/uv --max 3 --llm
rss-feeds https://www.youtube.com/@fireship --max 3 --llm

# 2. Multi-keyword OR search (-q), promo/noise exclusion (-x) & named consumer cursors (-c)
rss-feeds -t secu -q "CVE,Proxmox,Apache" -x "bon plan,godeal24" --max 10 --llm
rss-feeds --new -c mail-matin -t secu --max 10 --llm
rss-feeds --new -c bilan-hebdo --max 30 --llm
rss-feeds --new -c mail-matin --dry-run --llm  # Preview unseen items without marking seen

# 3. Explicit time & date windows (always sorted newest to oldest)
#    - Relative "time ago" windows require mn, h or J (order-independent):
rss-feeds --since 45mn --max 10 --llm
rss-feeds --from 10mn --to 45mn --max 10 --llm # Posted between 10 min ago and 45 min ago
rss-feeds --from 2h --to 6h --max 10 --llm
rss-feeds --from 2J --to 7J --max 15 --llm

#    - Local DST-aware clock & calendar windows require ':' or '/':
rss-feeds --from 10:00 --to 22:00 --max 10 --llm
rss-feeds --from 22/12 --to 30/12 --max 15 --llm
rss-feeds --from "22/06/2022 10:22" --to "22/08/2022 12:00" --max 25 --json

# 4. Full webpage Markdown extraction (Trafilatura)
rss-feeds extract https://www.cert.cyber.gouv.fr/actualite/CERTFR-2026-ACT-053/ --llm
rss-feeds extract https://example.com/article --max-chars 6000 --json
rss-feeds --new -c mail-matin -t secu --max 3 --full --max-chars 4000 --llm

# 5. Subscriptions, platform converters, permanent exclusions & health check
rss-feeds add https://www.it-connect.fr/feed/ -t sysadmin,secu -x "godeal24,bon plan" --llm
rss-feeds add https://github.com/astral-sh/uv -t python,outils --llm
rss-feeds add https://www.youtube.com/@fireship -t youtube,dev --llm
rss-feeds add https://www.reddit.com/r/homelab -t homelab --no-verify --llm
rss-feeds list --llm
rss-feeds check --llm                          # Live latency & HTTP health check across feeds
rss-feeds export -o subscriptions.opml
rss-feeds import subscriptions.opml --llm
rss-feeds remove "Fireship" --llm              # Ask user before removing feeds

# 6. SQLite state inspection & targeted reset (~/.local/state/rss-feeds/state.db)
rss-feeds state --llm
rss-feeds state reset -c mail-matin --llm      # Ask user before resetting state
rss-feeds state reset --older-than 30J --llm
```

Environment variables for unattended jobs (`cron`, `launchd`, scripts):
- `PATH="/opt/homebrew/bin:$HOME/.local/bin:/usr/bin:/bin"` and `UV_OFFLINE=1`
- `RSS_FEEDS_CONFIG=/path/to/feeds.json` (default `~/.config/rss-feeds/feeds.json`)
- `RSS_FEEDS_STATE_DB=/path/to/state.db` (default `~/.local/state/rss-feeds/state.db`)
- `RSS_FEEDS_RETENTION_DAYS=90` (`0` disables local article archiving)

---

## 3. Output Contracts

### A. `--llm` Grammar

`fetch --llm`:

```text
articles=2 feeds_ok=1/1 consumer=mail-matin marked_seen=2
- [IT-Connect] 2026-12-31 02:24 | Chiffrement : la NSA nomme les algorithmes fragilisés par l'IA | https://www.it-connect.fr/nsa-algorithmes-fragilises-p-256-ed25519/
  La NSA publie la liste des algorithmes fragilisés par l'IA, dont P-256 et Ed25519. Le NIST fixe leur fin à 2027 : voici ce qu'il faut savoir.
```

`check --llm`:

```text
checked=3 ok=3 failed=0
ok | Fireship | entries=15 36ms | https://www.youtube.com/feeds/videos.xml?channel_id=UCsBjURrPoezykLs9EqgamOA
ok | IT-Connect | entries=15 822ms | https://www.it-connect.fr/feed/
ok | Release notes from uv | entries=10 87ms | https://github.com/astral-sh/uv/releases.atom
```

`state --llm`:

```text
saved_feeds=3 seen_entries=4(bilan-hebdo:2,mail-matin:2) archived=15(90J) http_cache=3 unhealthy=0 db_bytes=335872
```

### B. `--json` Schema

`fetch --json` (automatic whenever `stdout` is piped):

```json
{
  "fetched_at": "2026-12-31T03:25:00Z",
  "count": 1,
  "only_new": true,
  "consumer": "mail-matin",
  "dry_run": false,
  "full": false,
  "time_window": null,
  "marked_seen": 1,
  "feeds": [
    {
      "feed_name": "IT-Connect",
      "feed_url": "https://www.it-connect.fr/feed/",
      "feed_type": "rss",
      "ok": true,
      "http_status": 304,
      "from_cache": true,
      "fetched_entries": 15,
      "error": null,
      "latency_ms": 41
    }
  ],
  "articles": [
    {
      "uid": "9a1c4f08d02e3a11f4c0935bc08e71a2",
      "feed_name": "IT-Connect",
      "feed_url": "https://www.it-connect.fr/feed/",
      "feed_tags": ["secu", "sysadmin"],
      "title": "Chiffrement : la NSA nomme les algorithmes fragilisés par l'IA",
      "url": "https://www.it-connect.fr/nsa-algorithmes-fragilises-p-256-ed25519/",
      "published_at": "2026-12-31T02:24:00Z",
      "published_ts": 1798683840,
      "author": null,
      "categories": [],
      "summary": "La NSA publie la liste des algorithmes fragilisés par l'IA, dont P-256 et Ed25519..."
    }
  ]
}
```

---

## 4. Integration Recipes

### A. Zero-Token Scheduled Guard (`agent-quotas` + `rss-feeds`)

```bash
export PATH="/opt/homebrew/bin:$HOME/.local/bin:/usr/bin:/bin"
export UV_OFFLINE=1

# 1. Stop at 0 tokens if no unseen security articles arrived
DIGEST="$(rss-feeds --new -c mail-matin -t secu --max 10 --llm)"
if printf '%s\n' "$DIGEST" | head -1 | grep -q '^articles=0 '; then
  exit 0
fi

# 2. Only invoke an AI agent when unseen articles exist and quota is healthy
if agent-quotas -a codex --no-tokens | jq -e '.agents.codex.usage_allowed == true and (.agents.codex.quotas["5h"].remaining_pct >= 20)' >/dev/null; then
  printf '%s\n' "$DIGEST"
fi
```

### B. Direct Python Import (`fetch_feeds`, `extract_article`)

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Developer/Echo/projects/cli-tools/output"))
from rss_feeds import extract_article, fetch_feeds

digest = fetch_feeds(
    tags=["secu"],
    only_new=True,
    consumer="mail-matin",
    search=["CVE", "Apache"],
    exclude=["bon plan", "godeal24"],
    limit=5,
)
for item in digest["articles"][:2]:
    full_page = extract_article(item["url"], max_chars=6000)
    print(full_page["title"], full_page["word_count"])
```

---

## 5. Restoring on a Fresh Mac

```bash
brew install uv
chmod +x ~/Developer/Echo/projects/cli-tools/output/rss_feeds.py
mkdir -p ~/.local/bin
ln -sfn ~/Developer/Echo/projects/cli-tools/output/rss_feeds.py ~/.local/bin/rss-feeds
```
