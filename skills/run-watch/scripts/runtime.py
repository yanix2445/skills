"""Supply time zones on hosts without system zoneinfo, including Windows."""
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import zoneinfo

uv, *args = sys.argv[1:]
if sys.version_info[:3] != (3, 15, 3) or sys.version_info.releaselevel != "final":
    raise SystemExit("Expected stable Python 3.15.3")
try:
    zoneinfo.ZoneInfo("Europe/Paris")
except zoneinfo.ZoneInfoNotFoundError:
    data = Path.home() / ".local/share/run-watch/runtime/tzdata-2026.6"
    zones = data / "tzdata/zoneinfo"
    if not (zones / "Europe/Paris").is_file():
        subprocess.run([uv, "--no-config", "pip", "install", "--python", sys.executable,
                        "--target", str(data), "--only-binary", ":all:", "tzdata==2026.6"], check=True)
    os.environ["PYTHONTZPATH"] = str(zones)
    zoneinfo.reset_tzpath()
    zoneinfo.ZoneInfo("Europe/Paris")
if not args:
    print(sys.executable)
else:
    raise SystemExit(subprocess.call([sys.executable, "-B", *args]))
