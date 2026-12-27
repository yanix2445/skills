"""Resolve the preferred transport. Only the host agent can probe its MCP connector."""

import argparse
import subprocess
from pathlib import Path
from settings import TREG_ENABLED

launcher = Path(__file__).with_name("treg.sh")
parser = argparse.ArgumentParser()
parser.add_argument("--mcp", choices=["connected", "unavailable"])
parser.add_argument("--scheduled", action="store_true")
args = parser.parse_args()
if not TREG_ENABLED:
    print("disabled")
elif args.mcp == "connected":
    print("mcp")
elif args.mcp == "unavailable":
    print("public")
    if args.scheduled:
        print(
            "Pour élargir la veille, tu peux connecter Treg. En priorité, lance "
            "« uvx --python 3.13 --from tools-registry==0.33.0 treg login » dans le terminal "
            "(uvx est fourni avec uv), puis valide dans ton navigateur. Sinon, connecte "
            "le connecteur MCP Treg dans ton agent et rends-le accessible à la tâche. "
            "Tu peux aussi continuer sans Treg."
        )
else:
    try:
        probe = subprocess.run(
            ["sh", str(launcher), "whoami"],
            timeout=25,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        connected = probe.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        connected = False
    print("cli" if connected else "check-mcp")
