#!/bin/sh
set -eu
python3 -B "$(dirname "$0")/settings.py" || exit $?
if [ -n "${RUN_WATCH_TEST_DIR:-}" ]; then
  case "${1:-}:${2:-}" in
    whoami:*|balance:*|catalog:search|catalog:get|call:*:free) ;;
    *) echo 'Test mode allows only diagnostics, discovery and explicit free routes.' >&2; exit 2 ;;
  esac
fi
if ! command -v uvx >/dev/null 2>&1; then
  echo 'uvx unavailable. Check Treg MCP in the host agent.' >&2
  exit 127
fi
exec uvx --python 3.13 --from tools-registry==0.33.0 treg "$@"
