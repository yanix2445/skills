---
name: rss-feeds
description: Fetches, filters, deduplicates and extracts Markdown from RSS, Atom and JSON Feed sources via rss-feeds. Use when checking tech watch or news feeds, filtering articles by tag or time/date window, extracting a full webpage article, managing saved feeds, or scripting RSS pipelines.
argument-hint: "[fetch|extract|add|list|remove|import|export|state] [URL...] [-t TAG] [--new] [--from X --to Y] [--max N] [--llm|--json]"
---

Read `references/usage.md` before integrating `rss-feeds` into Python, TypeScript, shell scripts, scheduled automations or JSON pipelines, or when managing OPML imports/exports and isolated state files; skip reading it for normal feed checks, article extraction or simple feed additions.

1. Run `~/.local/bin/rss-feeds --llm` (or `rss-feeds --llm` when `~/.local/bin` is on PATH) to scan saved feeds in compact plain text without ANSI codes, adding `-t <tag>` to target a topic, `-q <keyword>` to search, `--per-feed <N>` to balance sources, `--max <N>` to cap output, or passing one or more feed or website URLs directly to read them on the fly without saving them.
2. Filter by time using explicit units only: pass `mn`, `h` or `J` on `--since`, `--from` and `--to` for relative lookbacks into the past (`--since 45mn`, `--from 10mn --to 45mn`, `--from 2h --to 6h`, `--from 2J --to 7J`), and pass `:` or `/` for DST-aware local clock and calendar windows (`--from 10:00 --to 22:00`, `--from 22/12 --to 30/12`, `--from "22/06/2022 10:22" --to "22/08/2022 12:00"`); never pass bare unitless numbers like `--from 22`.
3. Prefer a two-step read to save context tokens: scan headlines and summaries first without `--full`, then run `rss-feeds extract <article-url> --llm --max-chars 6000` only on the articles worth reading in full (use `fetch --full --max-chars 4000` only when the user explicitly wants full bodies for a whole batch). Pass `--new` only when running an incremental check that should mark unseen articles as seen (add `--dry-run` to preview unseen items without consuming them), and switch to `--json` (or pipe stdout) when code or `jq` needs structured fields.
4. Manage subscriptions with `rss-feeds list --llm` and `rss-feeds add <url> -t <tag>` (passing a site homepage auto-discovers its RSS/Atom link), but never run `remove`, `import` overwrites or `state reset` without the user's explicit approval.

Summarize or answer from the retrieved articles concisely in the user's language with clickable links and publication dates (or deliver the requested automation/code integration), then stop.
