"""Select one private profile before importing any pipeline stage."""

from pathlib import Path
import json, os, re
from zoneinfo import ZoneInfo
from mailcheck import validate
from catalogue import ROOT, resolve


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


HOME = Path.home() / ".config/run-watch"
PROFILE = os.getenv("RUN_WATCH_PROFILE", "default")


def profile_path(name):
    if not re.fullmatch("[a-z0-9][a-z0-9-]{0,62}", name):
        raise ValueError("Use lowercase profile names with digits and dashes")
    if name == "default":
        return (
            Path(os.getenv("RUN_WATCH_CONFIG", str(HOME / "settings.json")))
            .expanduser()
            .resolve()
        )
    return HOME / "profiles" / name / "settings.json"


def configure(values, name):
    cfg = read(ROOT / "config/settings.json")
    cfg.update(values)
    # Keep existing archives discoverable when upgrading without an explicit path.
    if "output" not in values:
        old = Path.home() / ".local/share/run-watch"
        roots = [old] if name == "default" else [old / name, old / "profiles" / name]
        if any(
            (path / ".data/watch.sqlite3").is_file()
            or any(path.glob("*/published.json"))
            for path in roots
        ):
            cfg["output"] = str(old)
    if name != "default":
        # Separate archives even with a common workspace. Share the device spending cap.
        root = Path(cfg["output"]).expanduser()
        legacy = root / "profiles" / name
        cfg["output"] = str(legacy if legacy.exists() else root / name)
        base = profile_path("default")
        device = read(base) if base.is_file() else {}
        cfg["ledger"] = device.get(
            "ledger", read(ROOT / "config/settings.json")["ledger"]
        )
        if cfg["paid"] and not device.get("paid", False):
            raise ValueError("Paid access disabled on this device")
    if not Path(cfg["output"]).expanduser().is_absolute():
        raise ValueError("Choose an absolute workspace or ~/path")
    for key in ("paid", "treg", "discovery"):
        if type(cfg[key]) is not bool:
            raise ValueError(key + " must be boolean")
    for key in (
        "daily",
        "weekly",
        "brand",
        "signature",
        "footer",
        "sender",
        "recipient",
    ):
        value = cfg[key]
        if (
            not isinstance(value, str)
            or "\n" in value
            or "\r" in value
            or (key in ("daily", "weekly", "brand") and not value.strip())
        ):
            raise ValueError("Invalid " + key)
    validate(cfg)
    ZoneInfo(cfg["timezone"])
    rules = read(ROOT / "config/scoring.json")
    override = cfg.get("scoring", {})
    if set(override) - set(rules):
        raise ValueError("Unknown scoring rule")
    rules.update(override)
    limits = rules["limits"]
    if (
        len(limits) != 7
        or any(type(i) != int or i < 0 for i in limits)
        or sum(limits) != 100
    ):
        raise ValueError("Expected seven weights totalling 100")
    if not 0 <= rules["brief"] < rules["short"] < rules["full"] <= 100:
        raise ValueError("Invalid thresholds")
    for key in ("daily", "weekly"):
        lo, hi = rules[key]
        if not 0 < lo <= hi:
            raise ValueError("Invalid reading time")
    topics, sources = resolve(cfg)
    return cfg, rules, topics, sources


local = profile_path(PROFILE)
if PROFILE != "default" and not local.is_file():
    raise ValueError("Unknown profile: " + PROFILE)
SETTINGS, RULES, TOPICS, SOURCES = configure(
    read(local) if local.is_file() else {}, PROFILE
)
TREG_ENABLED = SETTINGS["treg"] and os.getenv("RUN_WATCH_NO_TREG") != "1"
OUTPUT = Path(SETTINGS["output"]).expanduser().resolve()
sandbox = os.getenv("RUN_WATCH_TEST_DIR")
if sandbox:
    scratch = Path(sandbox)
    if not scratch.is_absolute() or not scratch.is_dir():
        raise ValueError("Provide a dedicated absolute test directory")
    OUTPUT = scratch.resolve() / "test-profiles" / PROFILE
    SETTINGS.update(
        paid=False,
        provider="",
        delivery="archive",
        sender="",
        recipient="",
        ledger=str(OUTPUT / ".data/test-budget.sqlite3"),
    )


if __name__ == "__main__" and not TREG_ENABLED:
    raise SystemExit("Treg disabled. Continue with public sources.")
