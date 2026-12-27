#!/bin/sh
# Use only the Treg CLI. Never retry a failed call through another transport.
set -eu
if command -v treg >/dev/null 2>&1; then
  exec treg "$@"
fi
if command -v uvx >/dev/null 2>&1; then
  exec uvx --python 3.13 --from tools-registry==0.33.0 treg "$@"
fi
echo 'Treg CLI unavailable. Install treg or uvx for social coverage.' >&2
exit 127
