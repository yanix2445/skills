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
if [ -x "$local_bin/uv" ] && compatible "$local_bin/uv"; then
  uv="$local_bin/uv"
elif command -v uv >/dev/null 2>&1 && compatible uv; then
  uv=$(command -v uv)
else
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
  UV_UNMANAGED_INSTALL="$local_bin" sh "$installer" >&2
  uv="$local_bin/uv"
fi
compatible "$uv" || { echo "Expected uv 0.14.0" >&2; exit 1; }
find_python() {
  "$uv" --no-config python find --managed-python --no-python-downloads 3.15.3
}
if ! interpreter=$(find_python 2>/dev/null); then
  echo 'run-watch: installing uv-managed Python 3.15.3' >&2
  "$uv" --no-config python install --no-bin 3.15.3 >&2
  interpreter=$(find_python)
fi
exec "$interpreter" -B "$(dirname "$0")/runtime.py" "$uv" "$@"
