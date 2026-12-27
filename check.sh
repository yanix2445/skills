#!/bin/sh
set -eu
cd "$(dirname "$0")"
HOME=$(mktemp -d)
export HOME
unset RUN_WATCH_TEST_DIR RUN_WATCH_CONFIG RUN_WATCH_PROFILE RUN_WATCH_NO_TREG XDG_CONFIG_HOME XDG_DATA_HOME
for path in skills/*; do
  test -f "$path/SKILL.md"
  sh link-skills.sh "${path##*/}"
done
scripts=skills/run-watch/scripts
python3 -B "$scripts/run.py" doctor
python3 -B "$scripts/check-budget.py"
python3 -B "$scripts/check-render.py"
python3 -B "$scripts/check-profiles.py"
python3 -B "$scripts/run.py" demo
# Exercise both modes without network access or real credentials.
mkdir -p "$HOME/bin"
printf '%s\n' '#!/bin/sh' 'echo "uvx $*"' > "$HOME/bin/uvx"
printf '%s\n' '#!/bin/sh' 'exit 99' > "$HOME/bin/treg"
chmod +x "$HOME/bin/uvx" "$HOME/bin/treg"
export PATH="$HOME/bin:$PATH"
unset RUN_WATCH_NO_TREG
test "$(sh "$scripts/treg.sh" whoami)" = "uvx --python 3.13 --from tools-registry==0.33.0 treg whoami"
if RUN_WATCH_TEST_DIR="$HOME" sh "$scripts/treg.sh" call paid; then exit 1; fi
RUN_WATCH_TEST_DIR="$HOME" sh "$scripts/treg.sh" call test:free | grep 'call test:free'
if RUN_WATCH_NO_TREG=1 sh "$scripts/treg.sh" whoami; then exit 1; fi
echo '{"treg":false}' > "$HOME/settings.json"
export RUN_WATCH_CONFIG="$HOME/settings.json"
if sh "$scripts/treg.sh" balance; then exit 1; fi
python3 -B "$scripts/run.py" doctor | grep 'disabled'
echo 'Treg launcher and opt-out checks passed'
unset RUN_WATCH_CONFIG
isolated="$HOME/no-uvx"
mkdir "$isolated"
for tool in python3 dirname sh treg; do
  ln -s "$(command -v "$tool")" "$isolated/$tool"
done
status=0
PATH="$isolated" sh "$scripts/treg.sh" whoami || status=$?
test "$status" = 127
PATH="$isolated" python3 -B "$scripts/run.py" doctor | grep 'uvx .*unavailable'
PATH="$isolated" python3 -B "$scripts/run.py" demo
echo 'Offline preview without uvx passed'
