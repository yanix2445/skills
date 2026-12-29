"""Use native Treg when available, otherwise continue with public sources."""
import argparse
import sys
import subprocess
from pathlib import Path
from settings import TREG_ENABLED

launcher = Path(__file__).with_name("treg-cli.py")
parser = argparse.ArgumentParser()
parser.add_argument("--scheduled", action="store_true")
args = parser.parse_args()
if not TREG_ENABLED:
    print("disabled")
else:
    try:
        probe = subprocess.run(
            [sys.executable, "-B", str(launcher), "whoami"],
            timeout=25,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        connected = probe.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        connected = False
    print("cli" if connected else "public")
    if args.scheduled and not connected:
        print(
            "Pour élargir la veille, vérifie que la CLI native Treg 1.4.0 est disponible, "
            "puis lance « treg login » dans le terminal et valide dans ton navigateur. "
            "Tu peux aussi continuer sans Treg."
        )
