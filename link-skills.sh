#!/bin/sh
set -eu
base=$(CDPATH= cd -- "$(dirname "$0")" && pwd -P)
if [ "$#" -eq 0 ]; then
  echo 'Usage: sh link-skills.sh run-watch [another-skill ...]' >&2
  exit 2
fi
for name do
  if [ "$name" = run-watch ]; then
    interpreter=$(sh "$base/skills/run-watch/scripts/python.sh")
  else
    interpreter=python3
  fi
  "$interpreter" -B "$base/install-skill.py" "$name"
done
