"""Native Treg launcher shared by all supported platforms."""
import os
import shutil
import subprocess
import sys
from settings import TREG_ENABLED

if not TREG_ENABLED:
    raise SystemExit("Treg disabled. Continue with public sources.")
args = sys.argv[1:]
if os.getenv("RUN_WATCH_TEST_DIR") and not (
    args[:1] in (["whoami"], ["balance"])
    or args[:2] in (["catalog", "get"], ["catalog", "search"])
    or (len(args) >= 2 and args[0] == "call" and args[1].endswith(":free"))
):
    raise SystemExit("Test mode allows only diagnostics, discovery and explicit free routes.")
os.environ["TREG_NO_AUTO_UPDATE"] = "1"
cli = shutil.which("treg")
if not cli:
    print("Treg missing. Use public sources.", file=sys.stderr)
    sys.exit(127)
version = subprocess.run([cli, "--version"], capture_output=True, text=True, timeout=10)
if version.returncode or version.stdout.strip() != "treg 1.4.0":
    print("Expected Treg 1.4.0. Use public sources.", file=sys.stderr)
    sys.exit(126)
sys.exit(subprocess.call([cli, *args]))
