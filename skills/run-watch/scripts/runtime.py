"""Check the managed runtime and preserve an installation receipt across launches."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import shlex
import sqlite3
import subprocess
import sys
import zoneinfo

uv, action, py_action, method, *args = sys.argv[1:]
if sys.version_info[:3] != (3, 15, 3) or sys.version_info.releaselevel != "final":
    raise SystemExit("Expected stable Python 3.15.3")
root = Path.home() / ".local/share/run-watch/runtime"
root.mkdir(parents=True, exist_ok=True)
data = root / "tzdata-2026.6"
tz_installed = False
try:
    zoneinfo.ZoneInfo("Europe/Paris")
except zoneinfo.ZoneInfoNotFoundError:
    zones = data / "tzdata/zoneinfo"
    if not (zones / "Europe/Paris").is_file():
        subprocess.run([uv, "--no-config", "pip", "install", "--python", sys.executable,
                        "--target", str(data), "--only-binary", ":all:", "--require-hashes",
                        "-r", str(Path(__file__).with_name("tzdata.txt"))], check=True)
        tz_installed = True
    os.environ["PYTHONTZPATH"] = str(zones)
    zoneinfo.reset_tzpath()
    zoneinfo.ZoneInfo("Europe/Paris")

receipt = root / "installation.json"
if not args or not receipt.exists() or action != "reused" or py_action != "reused" or tz_installed:
    records = json.loads(receipt.read_text(encoding="utf-8")) if receipt.exists() else []
    commands = []
    if action == "brew":
        commands.append("brew install --force-bottle uv")
    elif action == "astral":
        installer = os.environ.pop("RUN_WATCH_INSTALLER")
        directory = str(Path(uv).parent)
        if os.name == "nt":
            commands.append("$env:UV_UNMANAGED_INSTALL = '" + directory.replace("'", "''")
                            + "'; & '" + installer.replace("'", "''") + "'")
        else:
            commands.append(f"UV_UNMANAGED_INSTALL={shlex.quote(directory)} sh {shlex.quote(installer)}")
    if py_action == "installed":
        commands.append("uv --no-config python install --no-bin 3.15.3")
    if tz_installed:
        commands.append(f'uv --no-config pip install --python "{sys.executable}" --target "{data}" '
                        f'--only-binary :all: --require-hashes -r "{Path(__file__).with_name("tzdata.txt")}"')
    def fingerprint(binary):
        with open(binary, "rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()
    current = dict(os=platform.system(), method=method, uv=str(Path(uv).resolve()),
                   python=sys.executable, uv_sha256=fingerprint(uv),
                   python_sha256=fingerprint(sys.executable))
    if commands or not records or records[-1]["runtime"] != current:
        records.append(dict(time=datetime.now(timezone.utc).isoformat(), runtime=current, uv_action=action, python_action=py_action,
                            commands=commands))
        temp = root / f"installation-{os.getpid()}.tmp"
        temp.write_text(json.dumps(records, indent=2), encoding="utf-8")
        temp.replace(receipt)
    if os.getenv("RUN_WATCH_UV_METHOD"):
        (root / "method").write_text(method + "\n", encoding="ascii")
    if not args:
        print(f"{current['os']} · uv 0.14.0 ({action}) · Python 3.15.3 ({py_action})", file=sys.stderr)
        for command in commands:
            print(command, file=sys.stderr)
        print(f"Installation history: {receipt}", file=sys.stderr)

if not args:
    print(sys.executable)
else:
    raise SystemExit(subprocess.call([sys.executable, "-B", *args]))
