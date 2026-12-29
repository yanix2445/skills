#!/bin/sh
set -eu
sh "$(dirname "$0")/python.sh" "$(dirname "$0")/settings.py" || exit $?
if [ -n "${RUN_WATCH_TEST_DIR:-}" ]; then
  case "${1:-}:${2:-}" in
    whoami:*|balance:*|catalog:search|catalog:get|call:*:free) ;;
    *) echo 'Test mode allows only diagnostics, discovery and explicit free routes.' >&2; exit 2 ;;
  esac
fi
export TREG_NO_AUTO_UPDATE=1
required=1.4.0
if ! command -v treg >/dev/null 2>&1; then
  echo 'Treg CLI unavailable. Check Treg MCP in the host agent.' >&2
  exit 127
fi
if [ "$(treg --version)" != "treg $required" ]; then
  echo "Expected Treg $required. Check Treg MCP in the host agent." >&2
  exit 126
fi
exec treg "$@"
