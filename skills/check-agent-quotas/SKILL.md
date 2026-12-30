---
name: check-agent-quotas
description: Checks presence, sign-in state, CLI binary paths, remaining 5h/7d quotas, provenance/scope and active-session token usage for Codex, Antigravity and Claude Code via agent-quotas. Use when checking AI quotas or token consumption, choosing an available agent before tasks, or integrating agent-quotas in scripts.
argument-hint: "[all|codex|agy|claude] [--llm|--json|--pretty] [--no-tokens] [--thread-id ID]"
---

Read `references/usage.md` before integrating `agent-quotas` into Python, TypeScript, shell scripts, unattended schedulers or JSON pipelines, or when diagnosing missing binaries, symlinks, local token counters or CLI sign-in states; skip reading it for a direct quota check.

1. Run `~/.local/bin/agent-quotas --llm` (or `agent-quotas --llm` when `~/.local/bin` is on PATH) to inspect all local agents in one line per agent without consuming model tokens, adding `-a codex`, `-a agy` or `-a claude` when only one agent is relevant.
2. Switch to `--json` (also selected automatically whenever stdout is piped) when code or `jq` needs structured fields (`present`, `connected`, `bin`, `usage_allowed`, `tokens_available`, `error`, and per-bucket `remaining_pct`, `resets_at`, `resets_in_s`, `window_minutes`, `source`, `observed_at`, `expired_reset`, `scope`, `tokens`). Add `--no-tokens` for transcript-free quota preflights, `--thread-id <id>` for strict Codex thread binding without fallback, `UV_OFFLINE=1` for offline scheduled runs, `--pretty` for the visual terminal card, or `from agent_quotas import get_quotas` inside Python.
3. Compare each connected agent's 5-hour and 7-day remaining percentages, reset timers and active-window token consumption (`<count>tok`) to judge real capacity and burn rate for upcoming tasks, using the lowest window on an agent (or on the target model family in Antigravity, `gemini` vs `claude`) as its effective ceiling.
4. Treat `disconnected` and `absent` states as read-only facts: tell the user which login or Homebrew command fixes them (`codex login`, `agy login`, `claude auth login`) without modifying accounts or signing out automatically.

Report the remaining percentages, reset countdowns, active-session token usage and connection status concisely in the user's language (or deliver the exact script/code integration requested), then stop.
