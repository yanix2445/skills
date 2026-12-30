# agent-quotas — Complete Guide and Integration Reference

`agent-quotas` is a local, zero-token CLI and Python module stored in Echo (`~/Developer/Echo/projects/cli-tools/output/agent_quotas.py`) and linked globally at `~/.local/bin/agent-quotas`. It inspects **OpenAI Codex** (`codex`), **Google Antigravity** (`agy`) and **Claude Code** (`claude`) in parallel using `uv` (PEP 723), `asyncio`, `orjson` and `rich`.

---

## 1. Mental Model: How Quotas Work

- **Zero LLM tokens**: `agent-quotas` queries local control planes and official quota endpoints (`codex app-server`, `agy usage --json`, `claude auth status` + `/usage`). Running it never spends prompt/completion tokens.
- **Rolling 5-hour vs 7-day windows**:
  - `5h` (`gemini_5h`, `claude_5h`, `5h`): short-term burst capacity. Even if `7d` is at `90%`, an agent with `5h=4%` will throttle until the 5-hour timer resets.
  - `7d` (`gemini_7d`, `claude_7d`, `7d`): weekly subscription allowance. Even if `5h` just refreshed to `100%`, a depleted `7d` window caps capacity until the weekly reset.
  - **Rule of thumb**: an agent's effective available capacity is `min(5h, 7d)` for the model family you plan to run (`~15%` comfortable floor for 1 standard task, `>= 35%` for multi-step or parallel work).
- **Model groups inside Antigravity (`agy`)**: Antigravity tracks Gemini models (`gemini_5h`, `gemini_7d`) separately from partner models (`claude_5h`, `claude_7d`). Gemini can be low while Claude-on-Antigravity is still at `100%`.
- **Quota-aligned token consumption (`5h` & `7d` sessions)**:
  - Each quota bucket also reports the tokens consumed on this Mac during its active quota cycle (`[resets_at - 5h, now]` and `[resets_at - 7d, now]`, or `0` when a bucket is untouched at `100%` with no active reset timer).
  - Provider counters are normalized so every agent uses the exact same definition: `input` (non-cached input + cache creation), `cached` (prompt-cache reads), `output` (generated output + reasoning), and `total` (`input + cached + output`).

---

## 2. Every CLI Command and Flag

```bash
# 1. Interactive human terminal (Rich rounded panel, smooth 1/8-block bars)
agent-quotas
agent-quotas --pretty          # Force graphical card even when stdout is not a TTY

# 2. AI Agent mode: strictly 1 compact line per agent (no ANSI)
agent-quotas --llm
agent-quotas -a codex --llm    # Single line for Codex only
agent-quotas -a agy --llm      # Single line for Antigravity only
agent-quotas -a claude --llm   # Single line for Claude Code only

# 3. Structured JSON mode (explicit flag OR automatic whenever stdout is piped)
agent-quotas --json
agent-quotas -a agy --json
agent-quotas | jq .            # Non-TTY stdout triggers JSON automatically

# 4. Unattended / scheduled quota preflight (no transcript reads, offline uv cache, optional Codex thread verification)
UV_OFFLINE=1 agent-quotas -a codex --no-tokens --json
UV_OFFLINE=1 agent-quotas -a codex --no-tokens --thread-id "$CODEX_THREAD_ID" --json
```

If a subprocess runs with a stripped `PATH` (cron, launchd, GUI app) that lacks `~/.local/bin`, invoke `~/.local/bin/agent-quotas` with `PATH="/opt/homebrew/bin:$HOME/.local/bin:/usr/bin:/bin"` so `/usr/bin/env -S uv` resolves Homebrew's `uv`.

---

## 3. Output Contracts

### A. `--llm` Grammar (for AI Agents & Prompts)

Each agent produces **exactly one line**:

```text
<agent_id> | <connected|disconnected|absent> [| <quota_tokens>]
```

Example:

```text
codex | connected | 5h=64%(4h23m,9.7Mtok) 7d=80%(6j18h,36.9Mtok)
agy | connected | gemini:5h=64%(2h20m,9.3Mtok),7d=62%(3j19h,49.5Mtok) claude:5h=100%(0tok),7d=100%(0tok)
claude | disconnected
```

- `connected`: CLI is signed in. Quota tokens show `<window>=<remaining_pct>%(<time_until_reset>,<tokens>tok)` when a timer is active, or `<window>=<remaining_pct>%(<tokens>tok)` (e.g. `100%(0tok)`) when untouched.
- `disconnected`: software is installed (`present=true`), but CLI is not authenticated.
- `absent`: neither the CLI nor the `.app` bundle is installed (`present=false`).

### B. `--json` Schema (for Scripts, Pipes & Apps)

```json
{
  "timestamp": "2026-12-30T09:04:08Z",
  "agents": {
    "codex": {
      "present": true,
      "connected": true,
      "bin": "/opt/homebrew/bin/codex",
      "usage_allowed": true,
      "tokens_available": true,
      "error": null,
      "quotas": {
        "5h": {
          "remaining_pct": 27.0,
          "resets_at": "2026-12-30T12:48:39Z",
          "resets_in_s": 13471,
          "window_minutes": 300,
          "source": "live",
          "observed_at": "2026-12-30T09:04:08Z",
          "expired_reset": false,
          "scope": { "limit_id": "codex", "limit_name": null, "model_slug": null, "plan_type": "plus", "slot": "primary" },
          "tokens": { "input": 291400, "cached": 20641200, "output": 68110, "total": 21000710 }
        },
        "7d": {
          "remaining_pct": 74.0,
          "resets_at": "2027-01-06T02:46:38Z",
          "resets_in_s": 582150,
          "window_minutes": 10080,
          "source": "live",
          "observed_at": "2026-12-30T09:04:08Z",
          "expired_reset": false,
          "scope": { "limit_id": "codex", "limit_name": null, "model_slug": null, "plan_type": "plus", "slot": "secondary" },
          "tokens": { "input": 644537, "cached": 47412190, "output": 152766, "total": 48209493 }
        }
      }
    },
    "agy": {
      "present": true,
      "connected": true,
      "bin": "/opt/homebrew/bin/agy",
      "usage_allowed": true,
      "tokens_available": true,
      "error": null,
      "quotas": {
        "gemini_5h": {
          "remaining_pct": 30.2,
          "resets_at": "2026-12-30T10:44:50Z",
          "resets_in_s": 6042,
          "window_minutes": 300,
          "source": "live",
          "observed_at": "2026-12-30T09:04:08Z",
          "expired_reset": false,
          "scope": { "raw_id": "gemini-5h", "group": "Gemini Models", "models": ["Gemini Neon", "Gemini Carbon"] },
          "tokens": { "input": 1105227, "cached": 13752962, "output": 226289, "total": 15084478 }
        },
        "claude_5h": {
          "remaining_pct": 90.5,
          "resets_at": "2026-12-30T10:36:03Z",
          "resets_in_s": 5517,
          "window_minutes": 300,
          "source": "live",
          "observed_at": "2026-12-30T09:04:08Z",
          "expired_reset": false,
          "scope": { "raw_id": "3p-5h", "group": "Claude and GPT models", "models": ["Claude Opus 5.5", "Claude Sonnet 5.5"] },
          "tokens": { "input": 16566, "cached": 11036, "output": 33, "total": 27635 }
        }
      }
    },
    "claude": {
      "present": true,
      "connected": false,
      "bin": "/opt/homebrew/bin/claude",
      "usage_allowed": null,
      "tokens_available": false,
      "error": "auth_required",
      "quotas": {}
    }
  }
}
```

Field notes:
- `agents`: ordered with `connected: true` entries first, followed by disconnected/absent entries in fixed order (`codex`, `agy`, `claude`).
- `bin` (`string | null`): absolute path to the resolved CLI executable (prioritizing `/opt/homebrew/bin/<cli>`). Strip before persisting sanitized public/watch reports.
- `usage_allowed` (`bool | null`): backend permission (`ordinaryUsageAllowed` and spend/rate-limit checks on Codex; positive live quota on Antigravity/Claude; `null` on cached-only or failed reads). A `false` value overrides positive percentages.
- `tokens_available` (`bool | null`): `true` when local transcript files exist on disk, `false` when no local transcript history exists on this machine, `null` when `--no-tokens` skips transcript reads.
- `error` (`string | null`): `null` when healthy, otherwise `"not_installed"`, `"binary_missing"`, `"auth_required"`, `"unknown_thread"`, `"timeout"`, `"usage_denied"`, `"usage_unavailable"`, `"live_unavailable"`, or `"command_failed"`.
- `remaining_pct` (`float`): `0.0` to `100.0`.
- `resets_in_s` (`int | null`): seconds remaining until quota refresh (`null` when untouched at `100%`).
- `window_minutes` (`int | null`): explicit provider duration (`300` for 5h, `10080` for 7d, or `null` if omitted — never guessed from `primary`/`secondary` position).
- `source` (`"live" | "cache"`): `"live"` from active CLI/RPC control plane, `"cache"` from a non-expired Codex `.jsonl` header when live lookup fails (expired cached windows are discarded rather than converted into `100%`).
- `observed_at` (`string | null`): UTC ISO-8601 timestamp of the live response or cached `.jsonl` event.
- `expired_reset` (`bool`): `true` only if a live response returned a past `resets_at` that was normalized to `100.0%`.
- `scope` (`object`): privacy-preserving bucket scope (`limit_id`, `plan_type`, optional `thread_provider`/`thread_model` on Codex; `raw_id`, `group`, `models` on Antigravity; `kind`, `model` on Claude Code).
- `tokens` (`{input, cached, output, total} | null`): local `.jsonl` session tokens consumed on this machine inside `[resets_at - window, now]`, or `null` when `--no-tokens` is passed.

---

## 4. Integration Recipes

### A. Bash / Zsh Guard with `jq`

```bash
# Require at least 20% left on Codex's 5h window before launching a batch job
if agent-quotas -a codex | jq -e '.agents.codex.connected and (.agents.codex.quotas["5h"].remaining_pct >= 20)' >/dev/null; then
  CODEX_BIN="$(agent-quotas -a codex | jq -r '.agents.codex.bin')"
  "$CODEX_BIN" exec "Run the task"
fi
```

### B. Pick the Connected Agent with Highest Bottleneck Quota (`jq`)

```bash
BEST_AGENT="$(
  agent-quotas | jq -r '
    [.agents | to_entries[]
      | select(.value.connected and (.value.quotas | length > 0))
      | {id: .key, bin: .value.bin, min_pct: ([.value.quotas[].remaining_pct] | min)}
    ] | sort_by(-.min_pct) | .[0].id // empty
  '
)"
```

### C. Direct Python Import (`get_quotas`)

Run with `uv run --with orjson --with rich` (or inside a project that already depends on `orjson` and `rich`):

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Developer/Echo/projects/cli-tools/output"))
from agent_quotas import get_quotas

report = get_quotas()  # or get_quotas("codex", include_tokens=False, thread_id="...")
agy = report["agents"]["agy"]
if agy["connected"] and agy["usage_allowed"] is True and agy["quotas"]["gemini_5h"]["remaining_pct"] >= 20.0:
    print("Ready:", agy["bin"])
```

### D. TypeScript / Node.js Subprocess

```typescript
import { execFile } from "node:child_process";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);

export async function readAgentQuotas() {
  const { stdout } = await execFileAsync(
    `${process.env.HOME}/.local/bin/agent-quotas`,
    ["--json"],
    { env: { ...process.env, PATH: `/opt/homebrew/bin:${process.env.HOME}/.local/bin:/usr/bin:/bin` } },
  );
  return JSON.parse(stdout);
}
```

---

## 5. How Collectors Work & Troubleshooting

| Agent | Homebrew Cask | Binary | Quota & Token Source | Auth Fix (user runs in terminal) |
| :--- | :--- | :--- | :--- | :--- |
| **Codex** | `codex` | `/opt/homebrew/bin/codex` | `codex app-server` (`account/rateLimits/read`) + `~/.codex/{sessions,archived_sessions}/**/*.jsonl` (`rate_limits` & deduplicated `token_count`) | `codex login` (`codex login status`) |
| **Antigravity** | `antigravity-cli` | `/opt/homebrew/bin/agy` | `agy usage --json` + `~/.gemini/{antigravity,antigravity-cli}/brain/*/.system_generated/logs/transcript.jsonl` (`PLANNER_RESPONSE`) | `agy login` (`agy usage`) |
| **Claude Code** | `claude-code` | `/opt/homebrew/bin/claude` | `claude auth status` + `claude -p "/usage" --output-format stream-json --verbose --no-session-persistence` + `~/.claude/projects/**/*.jsonl` (`assistant` deduplicated by `message.id`) | `claude auth login` (`claude auth status`) |

### Restoring on a Fresh Mac

```bash
brew install uv
brew install --cask codex claude-code antigravity-cli
chmod +x ~/Developer/Echo/projects/cli-tools/output/agent_quotas.py
mkdir -p ~/.local/bin
ln -sfn ~/Developer/Echo/projects/cli-tools/output/agent_quotas.py ~/.local/bin/agent-quotas
```
