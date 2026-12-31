---
name: rss-feeds
description: Fetches, filters, deduplicates and extracts Markdown from RSS, Atom and JSON Feed sources (sites, GitHub, YouTube, Reddit) via rss-feeds. Use when checking tech watch or news feeds, running --new consumer digests, filtering by tag or time window, or extracting an article.
argument-hint: "[fetch|extract|add|list|check|remove|import|export|state] [URL...] [-t TAG] [--new -c NAME] [--from X --to Y] [-q K] [-x K] [--max N] [--llm|--json]"
---

Read `references/usage.md` before integrating `rss-feeds` into Python, TypeScript, shell scripts, scheduled automations or JSON pipelines, or when managing OPML files and isolated state paths; skip reading it for normal feed checks, article extraction or simple feed additions.

1. Choose the right tool first: use `rss-feeds` for zero-cost recurring tech watch (blogs, security advisories, GitHub Releases, YouTube channels, subreddits) and public webpage extraction; switch to `find-docs` for library/API documentation, `cra` when a site blocks scripts with HTTP 403 anti-bot or requires a logged-in browser, and `treg` only for non-RSS external records.
2. Keep on-demand chat reads separate from automation cursors: in interactive chat, filter with `--since` or `--from`/`--to` without `--new` (using explicit `mn`, `h`, `J` units for relative lookbacks like `--from 10mn --to 6h`, and `:` or `/` for local DST-aware clock/calendar windows like `--from 10:00 --to 22:00` or `--from 22/12 --to 30/12`, never bare integers like `--from 22`). In scheduled or incremental workflows, pass `--new -c <consumer>` (such as `-c mail-matin` or `-c bilan-hebdo`, adding `--dry-run` when testing) and stop immediately without spending LLM tokens or sending empty digests whenever `articles=0`.
3. Save context tokens with a two-step read: scan headlines and cleaned summaries first via `~/.local/bin/rss-feeds --llm` (combining `-t <tag>`, multi-term OR `-q "CVE,Proxmox"`, noise exclusion `-x "bon plan,godeal24"`, `--per-feed <N>` and `--max <N>`), then run `rss-feeds extract <article-url> --llm --max-chars 6000` only on the 1 to 3 articles worth reading in full. Switch to `--json` (or pipe stdout) when code or `jq` needs structured fields.
4. Manage and diagnose subscriptions with `rss-feeds list --llm`, `rss-feeds check --llm` and `rss-feeds add <url> -t <tag> [-x <excluded-words>]` (passing a website homepage, `github.com/<org>/<repo>`, `youtube.com/@handle` or `reddit.com/r/<sub>` auto-discovers its feed), but never run `remove`, `import` overwrites or `state reset` without the user's explicit approval.

Summarize or answer from the retrieved articles concisely in the user's language with clickable links and publication dates (or deliver the requested automation/code integration), then stop.
