# rss-feeds (`v1.2.0`) — Complete Guide and Integration Reference

`rss-feeds` is an async HTTP/2 CLI and Python module installed at `~/.local/bin/rss-feeds` (standalone PEP 723 `uv` script using `httpx[http2]`, `feedparser`, `trafilatura`, `orjson`, `rich` and stdlib `sqlite3` in WAL mode). It normalizes **RSS (0.9x, 1.0/RDF, 2.0)**, **Atom (0.3, 1.0)** and **JSON Feed (1.0, 1.1)** sources—including automatic URL conversion for **GitHub Releases**, **YouTube channels/playlists** and **Reddit subreddits**—and pairs them with an embedded watch profile (`profile.json`), named presets (`-p`), a closed described tag catalog (`tags`) and a two-tier SQLite archive.

---

## 1. Mental Model, Profile & Tool Routing

- **Tool boundaries**:
  - `rss-feeds`: zero-token, zero-euro polling of recurring sources and public article Markdown extraction. It never calls an LLM, sends email or writes into notes on its own.
  - `find-docs` (`ctx7`): library/framework API documentation while coding.
  - `cra`: sites behind HTTP `403` anti-bot challenges, paywalls, logged-in sessions or pure client-side JS apps.
  - `treg`: paid/metered structured records when no RSS/Atom feed exists.
- **Embedded watch profile (`~/.config/rss-feeds/profile.json`)**:
  - Separates **who the user is** (`profile.json`) from **what they subscribe to** (`feeds.json`).
  - Precedence: `CLI flags > explicit preset (-p) > default_preset > profile globals > script defaults` (`--no-profile` disables it for one run).
  - `priority` and `ignore` use case- and accent-insensitive **whole-word** matching (`ad` matches `serveur AD` and `l'AD`, never `administrateur` or `ads`; 3+ letter words tolerate a trailing `s` like `vlan` → `VLANs`; trailing `*` matches families like `forti*` → `FortiGate`, `FortiOS`). **`ignore` always wins over `priority`**, and priority items (`★`) rank first before `--per-feed` and `--max` caps apply.
  - `budget` defines `max_chars` (enforced by code on `extract` and `fetch --full`) plus `digest_items` and `full_max` (emitted in `profile_budget:` for the agent to obey).
  - If `profile.json` is hand-edited with invalid JSON, read commands (`fetch`, `list`, `check`, `extract`, `state`) emit a warning with the exact line/column and continue without profile; write commands (`profile set`, `tags`) block to avoid overwriting user edits.
- **Presets & named `--consumer` cursors**:
  - `default_preset` (`apercu`: last `24h`, `new: false`) never advances any cursor and automatically steps aside whenever ad-hoc URLs, `-p`, `--new`, `-q` or `--since`/`--from`/`--to` are passed.
  - `matin` and `soir` share `consumer: "quotidien"` with a wide `14J` safety window so evening checks show only items unseen since morning and multi-day shutdowns never drop unread posts. `hebdo` and `alerte` keep independent cursors.
  - Whenever line 1 starts with `articles=0`, stop immediately with zero LLM calls and zero empty messages.
- **Two-tier SQLite archive & anti-purge guard**:
  - Metadata and summaries are retained for `retention_days` (`730` days = 2 years by default with a profile; `90` days without profile), while `raw_html_body` is cleared after `90` days to keep `state.db` compact.
  - Lowering `retention_days` never deletes existing older rows automatically: `rss-feeds` warns and requires confirmed `rss-feeds state prune` (`--yes` after user approval).

---

## 2. Every CLI Command and Flag

```bash
# 1. Profile inspection, agent interview blueprint & non-interactive save
rss-feeds profile show --llm
rss-feeds profile setup --questions --json     # Blueprint for 1-by-1 user interview in chat
rss-feeds profile set \
  --about "4-5 lines max (<= 700 chars) summarizing role, stack and watch goals." \
  --language fr \
  --priority "proxmox,glpi,pfsense,debian,ad,vlan,forti*" \
  --ignore "godeal24,bon plan,code promo" \
  --tag-def "secu:Failles, CVE et avis CERT" \
  --tag-def "sysadmin:Linux, Windows Server et outils d'admin" \
  --tag-def "reseau:Routage, VLAN, pare-feu et VPN" \
  --init-default-presets \
  --retention-days 730 --digest-items 7 --full-max 3 --max-chars 6000 --llm
rss-feeds profile reviewed --llm               # Reset periodic review reminder after user check

# 2. Closed tag catalog (updates profile, presets and feeds atomically)
rss-feeds tags --llm
rss-feeds tags add homelab "Proxmox, virtualisation et auto-hébergement" --llm
rss-feeds tags rename secu cyber --llm         # Add --yes only after approval if merging
rss-feeds tags remove homelab --yes --llm      # Ask user first; blocked if sole tag of a preset

# 3. Fetch via presets (-p), priority filter, ad-hoc URLs or explicit time windows
rss-feeds --llm                                # Uses cursor-free default_preset ('apercu')
rss-feeds -p matin --llm                       # Shared 'quotidien' cursor
rss-feeds -p soir --llm                        # Shared 'quotidien' cursor
rss-feeds -p hebdo --llm                       # Independent 'hebdo' cursor
rss-feeds -p alerte --llm                      # Only ★ priority articles on 'secu'
rss-feeds -p matin --max 5 --dry-run --llm     # Override preset options without marking seen
rss-feeds --priority-only --since 7J --llm     # On-demand ★ check without touching cursors
rss-feeds --no-profile --since 24h --llm       # Bypass profile ignores/priorities for one run

#    Explicit time & date windows (newest to oldest within ★ / regular groups):
rss-feeds --from 10mn --to 45mn --max 10 --llm
rss-feeds --from 10:00 --to 22:00 -x "bon plan" --max 10 --llm
rss-feeds --from 22/12 --to 30/12 --max 15 --llm
rss-feeds --from "22/06/2022 10:22" --to "22/08/2022 12:00" --max 25 --json

# 4. Parallel full webpage Markdown extraction (Trafilatura; uses profile budget.max_chars)
rss-feeds extract https://example.com/a1 https://example.com/a2 --llm
rss-feeds extract https://example.com/a1 --max-chars 6000 --json

# 5. Subscriptions, platform converters, OPML & health diagnostics
rss-feeds add https://www.it-connect.fr/feed/ -t sysadmin,secu -x "godeal24,bon plan" --llm
rss-feeds add https://github.com/astral-sh/uv -t dev --llm
rss-feeds add https://www.youtube.com/@fireship -t dev --llm
rss-feeds list --llm
rss-feeds check --llm
rss-feeds import subscriptions.opml --llm      # Filters unknown OPML tags (--register-tags adds them)
rss-feeds export -o subscriptions.opml

# 6. SQLite state inspection, confirmed archive pruning & targeted cursor reset
rss-feeds state --llm
rss-feeds state prune --yes --llm              # Ask user first
rss-feeds state reset -c quotidien --llm       # Ask user first
```

Environment variables for unattended jobs (`cron`, `launchd`, scripts):
- `PATH="/opt/homebrew/bin:$HOME/.local/bin:/usr/bin:/bin"` and `UV_OFFLINE=1`
- `RSS_FEEDS_CONFIG=/path/to/feeds.json` (default `~/.config/rss-feeds/feeds.json`)
- `RSS_FEEDS_PROFILE=/path/to/profile.json` (default `~/.config/rss-feeds/profile.json`)
- `RSS_FEEDS_STATE_DB=/path/to/state.db` (default `~/.local/state/rss-feeds/state.db`)

---

## 3. Output Contracts

### A. `--llm` Grammar

`fetch --llm` (with active profile and unseen articles):

```text
articles=2 priority=1 ignored=1 feeds_ok=2/2 preset=matin consumer=quotidien marked_seen=2
profile_budget: lang=fr digest_items=7 full_max=3 max_chars=6000
profile_about: Sysadmin apprentice with a Proxmox homelab; prioritize CVEs on my stack and practical Linux/networking tools.
- ★ [IT-Connect] 2026-12-30 05:00 | QEMU : cette faille permet de s’échapper d’une VM | https://www.it-connect.fr/qemu-cve-2026-137688-proxmox-evasion-vm/ (priorité: proxmox)
  Une faille dans QEMU (CVE-2026-137688) permet de sortir d'une VM pour viser l'hôte...
- [CERT-FR] 2026-12-30 00:00 | Vulnérabilité dans Apache Perl | https://www.cert.cyber.gouv.fr/avis/CERTFR-2026-AVI-1759/
  Une vulnérabilité a été découverte dans Apache Perl...
```

### B. `--json` Schema

`fetch --json` emits `{ "fetched_at", "count", "priority_count", "ignored_by_profile", "preset", "filter_tags", "only_new", "consumer", "dry_run", "full", "time_window", "marked_seen", "profile_active", "profile", "feeds", "articles" }`, where each article includes `"priority": true|false` (plus `"matched_priority": [...]` when true). Single-URL `extract --json` returns a single article object; multi-URL `extract --json` returns `{ "count", "ok_count", "articles", "errors" }`.

---

## 4. Integration Recipes

### A. Zero-Token Scheduled Guard (`agent-quotas` + `rss-feeds -p matin`)

```bash
export PATH="/opt/homebrew/bin:$HOME/.local/bin:/usr/bin:/bin"
export UV_OFFLINE=1

DIGEST="$(rss-feeds -p matin --llm)"
if printf '%s\n' "$DIGEST" | head -1 | grep -q '^articles=0 '; then
  exit 0
fi

if agent-quotas -a codex --no-tokens | jq -e '.agents.codex.usage_allowed == true and (.agents.codex.quotas["5h"].remaining_pct >= 20)' >/dev/null; then
  printf '%s\n' "$DIGEST"
fi
```

### B. Direct Python Import (`fetch_feeds`, `extract_articles`)

```python
from rss_feeds import extract_articles, fetch_feeds

digest = fetch_feeds(preset="matin", dry_run=True)
urls = [item["url"] for item in digest["articles"][:3]]
extracted = extract_articles(urls)
```
