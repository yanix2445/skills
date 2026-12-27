"""Offline diagnostic, no connector or credential access."""

import sys, shutil
from zoneinfo import ZoneInfo
from settings import (
    TOPICS,
    SOURCES,
    PROFILE,
    local,
    TREG_ENABLED,
    ROOT,
    SETTINGS,
    OUTPUT,
    read,
)

assert sys.version_info >= (3, 11), "Use Python 3.11+"
ZoneInfo(SETTINGS["timezone"])
for file in (
    "assets/newsletter.html",
    "references/scoring.md",
    "references/profiles.md",
    "scripts/profiles.py",
    "references/treg.md",
    "references/editorial.md",
    "references/treg-coverage.md",
    "references/run.md",
    "scripts/catalogue.py",
    "scripts/feeds.py",
    "scripts/scoring.py",
    "scripts/render.py",
    "scripts/budget.py",
    "scripts/run.py",
    "scripts/archive.py",
    "scripts/treg.sh",
    "scripts/treg-route.py",
):
    if not (ROOT / file).is_file():
        raise FileNotFoundError(file)
for row in read(ROOT / "examples/demo.json")["stories"]:
    if row[4] and not (ROOT / "examples" / row[4]).is_file():
        raise FileNotFoundError(row[4])
print("Profile:", PROFILE, "configured:", local.is_file(), "mode:", SETTINGS["mode"])
print(len(TOPICS), "topics,", sum(s["type"] == "feed" for s in SOURCES), "feeds")
print("Output:", OUTPUT, "HTML archived with each edition")
print(
    "Mail headers configured:",
    bool(SETTINGS["sender"] and SETTINGS["recipient"]),
    "Paid routes enabled:",
    SETTINGS["paid"],
)
print(
    "Treg via uvx (authentication unchecked):",
    (shutil.which("uvx") or "unavailable") if TREG_ENABLED else "disabled",
    "curl:",
    shutil.which("curl") or "missing for live feeds",
)
