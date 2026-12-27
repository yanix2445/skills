#!/bin/sh
set -eu
python3 -B "$(dirname "$0")/settings.py" || exit $?
if ! command -v uvx >/dev/null 2>&1; then
  echo 'uvx unavailable. Continue without Treg.' >&2
  exit 127
fi
exec uvx --python 3.13 --from tools-registry==0.33.0 treg "$@"
