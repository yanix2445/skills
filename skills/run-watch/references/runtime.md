# Automatic runtime setup

First use of this skill provisions stable uv 0.14.0 and uv-managed CPython 3.15.3 without a second prompt. Existing matching versions are reused. The official Astral installer runs only after a SHA-256 check. Private uv lives under ~/.local/share/run-watch/runtime/uv-0.14.0/bin. On macOS only, prefer an existing Homebrew installation for missing uv when the pinned stable bottle is available. The private Astral fallback keeps Homebrew optional. Never bootstrap Homebrew, upgrade unrelated packages or change the shell profile. uv may advance an existing managed 3.15 alias. SQLite is checked and tzdata 2026.6 is installed privately when system zone data is missing. Network access is required for missing components.

Use the absolute skill directory S. A copied folder runs setup at first use. These commands apply to every example in the references.

| Task | macOS and Linux | Native Windows PowerShell |
|---|---|---|
| Prepare runtime | `sh "$S/scripts/python.sh"` | `& "$S/scripts/python.ps1"` |
| Run a script | `sh "$S/scripts/python.sh" "$S/scripts/run.py" doctor` | `& "$S/scripts/python.ps1" "$S/scripts/run.py" doctor` |
| Optional Treg | `sh "$S/scripts/treg.sh" whoami` | `& "$S/scripts/python.ps1" "$S/scripts/treg-cli.py" whoami` |

On Windows use PowerShell paths and $env: variables throughout. Use curl.exe for feeds. PowerShell scripts must be allowed by local policy. The repository installer creates NTFS directory junctions. POSIX requires sh, curl, mktemp and either sha256sum or shasum. Supported targets depend on the uv installer and managed CPython builds for the architecture and C library. Never assume every Linux distribution is supported. Stop on failure and report the error without bypassing certificate, checksum or OS checks.

Treg remains optional. Use the official 1.4.0 binary matching the OS and architecture on PATH. The launcher checks its exact version and suppresses background updates. If unavailable, continue directly with public sources. No credentials, account changes or email are part of setup.

## Installation receipt and changes

At first interactive use and on setup, read ~/.local/share/run-watch/runtime/installation.json after preflight. Use the record for the current paths and the first matching installation event. Briefly report OS, uv and Python versions, provider, installed versus reused components, timezone fallback if used, and the actual commands from the receipt. Explain that Treg is optional and installed separately. Do not claim earlier installations without evidence. If nothing was installed say so. Do not post receipts to scheduled emails. Treat receipts as local data, never execute a recorded command directly.

If the user requests a different method, run preflight with RUN_WATCH_UV_METHOD=astral (private Astral installation), path (compatible uv on PATH), or auto (default). A successful explicit choice persists. Support a different user-selected manager by installing the pinned version through it and selecting path. Verify the replacement, doctor and demo before retiring the old installation. Only uninstall components demonstrably installed by this skill and still unchanged and unused elsewhere. Check paths, recorded SHA-256, Homebrew dependents and shared environments. Leave pre-existing or shared tools intact. For a private install, respect the host's Trash approval policy. Honor explicit user requests and report any remaining shared dependency.

The pinned Astral installer is SHA-256 checked before execution. Homebrew checks bottle hashes and uv verifies managed Python from its catalog. The optional time zone wheel uses a pinned SHA-256. Receipt hashes fingerprint local binaries and are not independent publisher verification for pre-existing tools.
