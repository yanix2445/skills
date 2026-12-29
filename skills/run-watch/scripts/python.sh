#!/bin/sh
# Bootstrap without Python, then run one skill script with the managed interpreter.
set -eu
: "${HOME:?run-watch requires a user home directory}"
local_bin="$HOME/.local/share/run-watch/runtime/uv-0.14.0/bin"
compatible() {
  case "$("$1" --version 2>/dev/null)" in
    "uv 0.14.0"|"uv 0.14.0 "*) return 0 ;;
    *) return 1 ;;
  esac
}
root="$HOME/.local/share/run-watch/runtime"
method=${RUN_WATCH_UV_METHOD:-}
if [ -z "$method" ] && [ -f "$root/method" ]; then
  IFS= read -r method < "$root/method" || :
fi
method=${method:-auto}
case "$method" in auto|astral|path) ;; *) echo "Invalid RUN_WATCH_UV_METHOD" >&2; exit 2 ;; esac
uv=
action=reused
if [ "$method" != path ] && [ -x "$local_bin/uv" ] && compatible "$local_bin/uv"; then
  uv="$local_bin/uv"
elif [ "$method" != astral ] && command -v uv >/dev/null 2>&1 && compatible uv; then
  uv=$(command -v uv)
elif [ "$method" = path ]; then
  echo 'Expected uv 0.14.0 on PATH' >&2
  exit 1
elif [ "$method" = auto ] && [ "$(uname -s)" = Darwin ]; then
  brew=$(command -v brew || :)
  for candidate in "$brew" /opt/homebrew/bin/brew /usr/local/bin/brew; do
    if [ -x "$candidate" ]; then brew=$candidate; break; fi
  done
  if [ -n "$brew" ]; then
    export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1
    prefix=$("$brew" --prefix uv 2>/dev/null || :)
    if [ -n "$prefix" ] && compatible "$prefix/bin/uv"; then
      uv="$prefix/bin/uv"
    elif [ -n "$prefix" ] && [ -z "$("$brew" list --versions uv 2>/dev/null || :)" ] &&
        "$brew" info --formula uv 2>/dev/null | grep -Eq 'stable 0[.]14[.]0 [(]bottled[)]' &&
        "$brew" install --force-bottle uv >&2 && compatible "$prefix/bin/uv"; then
      uv="$prefix/bin/uv"
      action=brew
    else
      echo "run-watch: no compatible Homebrew bottle, using Astral" >&2
    fi
  fi
fi
if [ -z "$uv" ]; then
  action=astral
  echo 'run-watch: installing uv 0.14.0 for this user' >&2
  mkdir -p "$local_bin"
  installer=$(mktemp "$local_bin/install-uv.XXXXXXXX")
  curl --proto '=https' --proto-redir '=https' --max-time 90 -fsSL \
    https://astral.sh/uv/0.14.0/install.sh -o "$installer"
  if command -v sha256sum >/dev/null 2>&1; then
    digest=$(sha256sum "$installer")
  else
    digest=$(shasum -a 256 "$installer")
  fi
  if [ "${digest%% *}" != 1cf969be5fcc047c827961e3d01261692caa370a456a3c422cdb1e8baed247f3 ]; then
    echo 'run-watch: uv installer checksum mismatch, stopping.' >&2
    exit 1
  fi
  export RUN_WATCH_INSTALLER="$installer"
  UV_UNMANAGED_INSTALL="$local_bin" sh "$installer" >&2
  uv="$local_bin/uv"
fi
compatible "$uv" || { echo "Expected uv 0.14.0" >&2; exit 1; }
find_python() {
  "$uv" --no-config python find --managed-python --no-python-downloads 3.15.3
}
py_action=reused
if ! interpreter=$(find_python 2>/dev/null); then
  echo 'run-watch: installing uv-managed Python 3.15.3' >&2
  "$uv" --no-config python install --no-bin 3.15.3 >&2
  py_action=installed
  interpreter=$(find_python)
fi
exec "$interpreter" -B "$(dirname "$0")/runtime.py" "$uv" "$action" "$py_action" "$method" "$@"
