"""Local checks by default. Only explicit live diagnostics may probe Treg."""

import argparse
import subprocess
from mailcheck import status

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
    "references/delivery.md",
    "scripts/mailcheck.py",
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
    "scripts/python.ps1",
    "scripts/runtime.py",
    "scripts/treg-cli.py",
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
    "Treg CLI (authentication unchecked):",
    (shutil.which("treg") or "unavailable") if TREG_ENABLED else "disabled",
    "curl:",
    shutil.which("curl") or "missing for live feeds",
)

parser = argparse.ArgumentParser()
parser.add_argument("--live", action="store_true")
parser.add_argument("--mcp", choices=["connected", "unavailable"])
parser.add_argument("--provider")
parser.add_argument("--verified-sender")
parser.add_argument("--mail-problem", choices=["disconnected", "unavailable", "no-html"])
args = parser.parse_args()
print("Delivery:", SETTINGS["delivery"], SETTINGS["provider"])
print("Mail connection:", status(SETTINGS, args.provider, args.verified_sender, args.mail_problem))
if args.live:
    command = [sys.executable, "-B", str(ROOT / "scripts/treg-route.py")]
    if args.mcp:
        command.extend(["--mcp", args.mcp])
    print("Treg route:", subprocess.check_output(command, text=True).strip())
