#!/bin/sh
set -eu
cd "$(dirname "$0")"
HOME=$(mktemp -d)
export HOME
unset RUN_WATCH_CONFIG XDG_CONFIG_HOME XDG_DATA_HOME
for path in skills/*; do
  test -f "$path/SKILL.md"
  sh link-skills.sh "${path##*/}"
done
scripts=skills/run-watch/scripts
python3 -B "$scripts/run.py" doctor
python3 -B "$scripts/check-budget.py"
python3 -B "$scripts/check-render.py"
python3 -B "$scripts/run.py" demo
