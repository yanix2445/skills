# Automatic runtime setup

Installing this skill provisions stable uv 0.14.0 and uv-managed CPython 3.15.3 without a second prompt. Existing matching versions are reused. The official Astral installer runs only after a SHA-256 check. Private uv lives under ~/.local/share/run-watch/runtime/uv-0.14.0/bin. No package manager, sudo or shell profile change is required. uv may advance an existing managed 3.15 alias. SQLite is checked and tzdata 2026.6 is installed privately when system zone data is missing. Network access is required for missing components.

Use the absolute skill directory S. A copied folder runs setup at first use. These commands apply to every example in the references.

| Task | macOS and Linux | Native Windows PowerShell |
|---|---|---|
| Prepare runtime | `sh "$S/scripts/python.sh"` | `& "$S/scripts/python.ps1"` |
| Run a script | `sh "$S/scripts/python.sh" "$S/scripts/run.py" doctor` | `& "$S/scripts/python.ps1" "$S/scripts/run.py" doctor` |
| Optional Treg | `sh "$S/scripts/treg.sh" whoami` | `& "$S/scripts/python.ps1" "$S/scripts/treg-cli.py" whoami` |

On Windows use PowerShell paths and $env: variables throughout. Use curl.exe for feeds. PowerShell scripts must be allowed by local policy. The repository installer creates NTFS directory junctions. POSIX requires sh, curl, mktemp and either sha256sum or shasum. Supported targets depend on the uv installer and managed CPython builds for the architecture and C library. Never assume every Linux distribution is supported. Stop on failure and report the error without bypassing certificate, checksum or OS checks.

Treg remains optional. Use the official 1.4.0 binary matching the OS and architecture on PATH. The launcher checks its exact version and suppresses background updates. If unavailable, follow the MCP and public fallbacks. No credentials, account changes or email are part of setup.
