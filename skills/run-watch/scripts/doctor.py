"""Offline diagnostic, no connector or credential access."""

import sys, shutil, re
from zoneinfo import ZoneInfo
from settings import TREG_ENABLED, ROOT, SETTINGS, OUTPUT, preview_path, read

assert sys.version_info >= (3, 11), "Use Python 3.11+"
ZoneInfo("Europe/Paris")
for file in (
    "assets/newsletter.html",
    "references/scoring.md",
    "references/treg.md",
    "references/editorial.md",
    "references/treg-coverage.md",
    "references/run.md",
    "scripts/run.py",
    "scripts/treg.sh",
):
    if not (ROOT / file).is_file():
        raise FileNotFoundError(file)
for row in read(ROOT / "examples/demo.json")["stories"]:
    if row[4] and not (ROOT / "examples" / row[4]).is_file():
        raise FileNotFoundError(row[4])
s = (ROOT / "sources/catalogue.md").read_text(encoding="utf-8")
feeds = s.split("## Public feeds")[1].split("## People")[0]
print(
    len(read(ROOT / "config/topics.json")),
    "topics,",
    len(
        set(
            re.findall(
                r"\]\((https://(?!www.youtube.com/(?:@|channel/))[^)]+)\)", feeds
            )
        )
    ),
    "feeds",
)
print("Output:", OUTPUT, "Preview:", preview_path())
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
