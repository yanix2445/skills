#!/bin/sh
set -eu
cd "$(dirname "$0")"
HOME=$(mktemp -d)
export HOME
unset RUN_WATCH_TEST_DIR RUN_WATCH_CONFIG RUN_WATCH_PROFILE RUN_WATCH_NO_TREG XDG_CONFIG_HOME XDG_DATA_HOME
# Keep offline tests independent of real downloads.
mkdir -p "$HOME/bin"
cat > "$HOME/bin/uv" <<'STUB'
#!/bin/sh
case "$*" in
  --version) echo "uv 0.14.0" ;;
  "--no-config python find --managed-python --no-python-downloads 3.15.3")
    test -f "$HOME/managed" || exit 1
    command -v python3 ;;
  "--no-config python install --no-bin 3.15.3")
    test ! -f "$HOME/managed" || exit 99
    touch "$HOME/managed" ;;
  *) exit 98 ;;
esac
STUB
chmod +x "$HOME/bin/uv"
export PATH="$HOME/bin:$PATH"
for path in skills/*; do
  test -f "$path/SKILL.md"
  sh link-skills.sh "${path##*/}"
done
installed="$HOME/.agents/skills/run-watch"
test -d "$installed" && test ! -L "$installed"
test "$HOME/.claude/skills/run-watch" -ef "$installed"
test ! "$installed/SKILL.md" -ef skills/run-watch/SKILL.md
sh link-skills.sh run-watch
printf '\nLocal customization\n' >> "$installed/SKILL.md"
if sh link-skills.sh run-watch; then exit 1; fi
grep -qx 'Local customization' "$installed/SKILL.md"
scripts="$installed/scripts"
test -f "$HOME/managed"
sh "$scripts/python.sh"
python3 -B "$scripts/run.py" doctor
python3 -B "$scripts/check-budget.py"
python3 -B "$scripts/check-render.py"
python3 -B "$scripts/check-profiles.py"
python3 -B "$scripts/run.py" demo
# Exercise both modes without network access or real credentials.
mkdir -p "$HOME/bin"
printf '%s\n' '#!/bin/sh' 'test "$TREG_NO_AUTO_UPDATE" = 1 || exit 99' 'if [ "$1" = --version ]; then echo "treg ${FAKE_VERSION:-1.4.0}"; else echo "treg $*"; fi' > "$HOME/bin/treg"
chmod +x "$HOME/bin/treg"
export PATH="$HOME/bin:$PATH"
unset RUN_WATCH_NO_TREG
test "$(sh "$scripts/treg.sh" whoami)" = "treg whoami"
if RUN_WATCH_TEST_DIR="$HOME" sh "$scripts/treg.sh" call paid; then exit 1; fi
RUN_WATCH_TEST_DIR="$HOME" sh "$scripts/treg.sh" call test:free | grep 'call test:free'
if RUN_WATCH_NO_TREG=1 sh "$scripts/treg.sh" whoami; then exit 1; fi
route="$scripts/treg-route.py"
test "$(python3 -B "$route")" = cli
test "$(FAKE_VERSION=0.33.0 python3 -B "$route")" = check-mcp
test "$(RUN_WATCH_NO_TREG=1 python3 -B "$route" --scheduled)" = disabled
test "$(python3 -B "$route" --mcp connected --scheduled)" = mcp
test "$(python3 -B "$route" --mcp unavailable)" = public
python3 -B "$route" --mcp unavailable --scheduled | grep -q 'treg login.*MCP'
printf '%s\n' '#!/bin/sh' 'exit 1' > "$HOME/bin/treg"
test "$(python3 -B "$route")" = check-mcp
python3 -B "$scripts/run.py" doctor --live | grep 'Treg route: check-mcp'
python3 -B "$scripts/run.py" doctor --live --mcp connected | grep 'Treg route: mcp'
python3 -B "$scripts/run.py" doctor --live --mcp unavailable | grep 'Treg route: public'
echo '{"treg":false}'  > "$HOME/settings.json"
export RUN_WATCH_CONFIG="$HOME/settings.json"
test "$(python3 -B "$route" --mcp unavailable --scheduled)" = disabled
if sh "$scripts/treg.sh" balance; then exit 1; fi
python3 -B "$scripts/run.py" doctor | grep 'disabled'
python3 -B "$scripts/run.py" doctor --live | grep 'Treg route: disabled'
echo 'Treg launcher and opt-out checks passed'
unset RUN_WATCH_CONFIG
isolated="$HOME/no-treg"
mkdir "$isolated"
for tool in python3 dirname sh uv; do
  ln -s "$(command -v "$tool")" "$isolated/$tool"
done
status=0
PATH="$isolated" sh "$scripts/treg.sh" whoami || status=$?
test "$status" = 127
test "$(PATH="$isolated" python3 -B "$route")" = check-mcp
PATH="$isolated" python3 -B "$scripts/run.py" doctor | grep 'Treg CLI .*unavailable'
PATH="$isolated" python3 -B "$scripts/run.py" demo
echo 'Offline preview without treg passed'

# Simulate a clean Mac with Homebrew, then a different user preference.
(
  export HOME=$(mktemp -d)
  mkdir -p "$HOME/mock" "$HOME/formula/bin"
  cp "$(command -v uv)" "$HOME/uv-stub"
  export PATH="$HOME/mock:$(dirname "$(command -v python3)"):/usr/bin:/bin"
  printf '%s\n' '#!/bin/sh' 'echo Darwin' > "$HOME/mock/uname"
  cat > "$HOME/mock/brew" <<'STUB'
#!/bin/sh
case "$*" in
  "--prefix uv") echo "$HOME/formula" ;;
  "list --versions uv") exit 1 ;;
  "info --formula uv") echo '==> uv: stable 0.14.0 (bottled), HEAD' ;;
  "install --force-bottle uv") cp "$HOME/uv-stub" "$HOME/formula/bin/uv" ;;
  *) exit 99 ;;
esac
STUB
  chmod +x "$HOME/mock/uname" "$HOME/mock/brew"
  # Hide the host uv while keeping the real interpreter.
  ln -s "$(command -v python3)" "$HOME/mock/python3"
  export PATH="$HOME/mock:/usr/bin:/bin"
  sh "$scripts/python.sh"
  sh "$scripts/python.sh"
  receipt="$HOME/.local/share/run-watch/runtime/installation.json"
  test "$(grep -c 'brew install --force-bottle uv' "$receipt")" = 1
  cp "$HOME/uv-stub" "$HOME/mock/uv"
  RUN_WATCH_UV_METHOD=path sh "$scripts/python.sh"
  grep -q '"method": "path"' "$receipt"
  printf '%s\n' '#!/bin/sh' 'exit 0' > "$HOME/mock/curl"
  chmod +x "$HOME/mock/curl"
  if RUN_WATCH_UV_METHOD=astral sh "$scripts/python.sh" 2>"$HOME/error"; then exit 1; fi
  grep -q 'checksum mismatch' "$HOME/error"
  grep -qx path "$HOME/.local/share/run-watch/runtime/method"
)
