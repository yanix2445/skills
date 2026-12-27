"""Portable defaults with optional machine-local overrides."""

from pathlib import Path
import json, os

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


SETTINGS = read(ROOT / "config/settings.json")
RULES = read(ROOT / "config/scoring.json")
local = Path(
    os.environ.get("RUN_WATCH_CONFIG", "~/.config/run-watch/settings.json")
).expanduser()
if local.is_file():
    SETTINGS.update(read(local))
if type(SETTINGS["paid"]) is not bool:
    raise ValueError("paid must be a boolean")
if type(SETTINGS["treg"]) is not bool:
    raise ValueError("treg must be a boolean")
TREG_ENABLED = SETTINGS["treg"] and os.getenv("RUN_WATCH_NO_TREG") != "1"
OUTPUT = Path(SETTINGS["output"]).expanduser().resolve()


def preview_path():
    value = SETTINGS["preview"]
    return Path(value).expanduser() if value else OUTPUT / "digest.html"


if __name__ == "__main__" and not TREG_ENABLED:
    raise SystemExit("Treg disabled. Continue with public sources.")
