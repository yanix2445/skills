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

---

## 2. Every CLI Command and Flag

```bash
# 1. Interactive human terminal (Rich rounded panel, smooth 1/8-block bars)
agent-quotas
agent-quotas --pretty          # Force graphical card even when stdout is not a TTY

# 2. AI Agent mode: strictly 1 compact line per agent (<= 78 chars, no ANSI)
agent-quotas --llm
agent-quotas -a codex --llm    # Single line for Codex only
agent-quotas -a agy --llm      # Single line for Antigravity only
agent-quotas -a claude --llm   # Single line for Claude Code only

# 3. Structured JSON mode (explicit flag OR automatic whenever stdout is piped)
agent-quotas --json
agent-quotas -a agy --json
agent-quotas | jq .            # Non-TTY stdout triggers JSON automatically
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
codex | connected | 5h=45%(3h48m) 7d=91%(6j22h)
agy | connected | gemini:5h=75%(4h43m),7d=94%(6j23h) claude:5h=100%,7d=100%
claude | disconnected
```

- `connected`: CLI is signed in. Quota tokens show `<window>=<remaining_pct>%(<time_until_reset>)`. When a bucket is untouched (`100%` with no active reset timer), the parentheses are omitted (`claude:5h=100%,7d=100%`).
- `disconnected`: software is installed (`present=true`), but CLI is not authenticated.
- `absent`: neither the CLI nor the `.app` bundle is installed (`present=false`).

### B. `--json` Schema (for Scripts, Pipes & Apps)

```json
{
  "timestamp": "2026-12-30T04:33:55Z",
  "agents": {
    "codex": {
      "present": true,
      "connected": true,
      "bin": "/opt/homebrew/bin/codex",
      "quotas": {
        "5h": {
          "remaining_pct": 24.0,
          "resets_at": "2026-12-30T07:46:38Z",
          "resets_in_s": 11563
        },
        "7d": {
          "remaining_pct": 88.0,
          "resets_at": "2027-01-06T02:46:38Z",
          "resets_in_s": 598363
        }
      }
    },
    "agy": {
      "present": true,
      "connected": true,
      "bin": "/opt/homebrew/bin/agy",
      "quotas": {
        "gemini_5h": { "remaining_pct": 75.0, "resets_at": "2026-12-30T09:16:55Z", "resets_in_s": 16980 },
        "gemini_7d": { "remaining_pct": 94.0, "resets_at": "2027-01-06T03:55:07Z", "resets_in_s": 602472 },
        "claude_5h": { "remaining_pct": 100.0, "resets_at": null, "resets_in_s": null },
        "claude_7d": { "remaining_pct": 100.0, "resets_at": null, "resets_in_s": null }
      }
    },
    "claude": {
      "present": true,
      "connected": false,
      "bin": "/opt/homebrew/bin/claude",
      "quotas": {}
    }
  }
}
```

Field notes:
- `agents`: ordered with `connected: true` entries first, followed by disconnected/absent entries in fixed order (`codex`, `agy`, `claude`).
- `bin` (`string | null`): absolute path to the resolved CLI executable (prioritizing `/opt/homebrew/bin/<cli>`). Downstream scripts can execute this path directly instead of relying on `PATH`.
- `remaining_pct` (`float`): `0.0` to `100.0`. Expired `resets_at` timestamps are automatically normalized to `100.0` with `resets_at: null`.
- `resets_in_s` (`int | null`): seconds remaining until quota refresh (`null` when untouched at `100%`).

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

report = get_quotas()          # or get_quotas("codex")
agy = report["agents"]["agy"]
if agy["connected"] and agy["quotas"]["gemini_5h"]["remaining_pct"] >= 20.0:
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

| Agent | Homebrew Cask | Binary | Quota Source | Auth Fix (user runs in terminal) |
| :--- | :--- | :--- | :--- | :--- |
| **Codex** | `codex` | `/opt/homebrew/bin/codex` | `codex app-server` (`account/rateLimits/read`) reconciled with latest `~/.codex/sessions/**/*.jsonl` `rate_limits` | `codex login` (`codex login status`) |
| **Antigravity** | `antigravity-cli` | `/opt/homebrew/bin/agy` | `agy usage --json` (`command.data.groups[*].buckets[*]`) | `agy login` (`agy usage`) |
| **Claude Code** | `claude-code` | `/opt/homebrew/bin/claude` | `claude auth status` + `claude -p "/usage" --output-format stream-json --verbose --no-session-persistence` | `claude auth login` (`claude auth status`) |

### Restoring on a Fresh Mac

```bash
brew install uv
brew install --cask codex claude-code antigravity-cli
chmod +x ~/Developer/Echo/projects/cli-tools/output/agent_quotas.py
mkdir -p ~/.local/bin
ln -sfn ~/Developer/Echo/projects/cli-tools/output/agent_quotas.py ~/.local/bin/agent-quotas
```
