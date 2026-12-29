#!/bin/sh
set -eu
base=$(dirname "$0")
exec sh "$base/python.sh" "$base/treg-cli.py" "$@"
