"""Profile-local collection, offline weekly selection and edition archives."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from datetime import datetime, timedelta
from contextlib import closing

sys.dont_write_bytecode = True
from settings import TOPICS, SETTINGS, ROOT, read
from archive import (
    DB,
    ZONE,
    now,
    stamp,
    connect,
    store_collection,
    supplement,
    archive,
    delivery,
    candidates,
    history,
)


def cutoff(value):
    if value:
        return stamp(value)
    current = datetime.now(ZONE)
    end = current.replace(hour=18, minute=0, second=0, microsecond=0)
    return stamp(end if current >= end else end - timedelta(days=1))


def render_issue(args):
    demo = args.mode == "demo"
    file = ROOT / "examples/demo.json" if demo else Path(args.file).resolve()
    data = read(file)
    if demo and (SETTINGS["mode"] != "provided" or SETTINGS.get("scoring")):
        from scoring import LIMITS

        data.update(
            headline=SETTINGS["daily"],
            preview="Aperçu des rubriques",
            date="Démonstration",
            stories=[],
            ratings=[],
            timestamps={},
        )
        for i, topic in enumerate(TOPICS):
            url = f"https://example.org/{i}"
            data["stories"].append(
                [topic, "Exemple · " + topic, "Exemple fictif", [], "", "Démo", "", url]
            )
            data["timestamps"][url] = {"example": True}
            data["ratings"].append(
                dict(points=LIMITS, short="Exemple fictif", reason="Démo")
            )
    if not demo and (
        data.get("demo") or any(x.get("example") for x in data["timestamps"].values())
    ):
        raise ValueError("Examples are restricted to demo mode")
    from render import render

    result = render(data, demo, image_dir=file.parent)
    if args.mode == "render":
        with closing(connect()) as db:
            nid, md, html = archive(db, data, result)
        print("Edition:", nid)
    else:
        folder = Path(
            tempfile.mkdtemp(prefix="run-watch-", dir=os.getenv("RUN_WATCH_TEST_DIR"))
        )
        print("Run:", folder)
        md, html = folder / "digest.md", folder / "digest.html"
        md.write_text(result["markdown"], encoding="utf-8")
        html.write_text(result["html"], encoding="utf-8")
    print("Markdown:", md)
    print("HTML:", html)
    if args.eml:
        with args.eml.open("xb") as file:
            file.write(result["mail"])
        print("EML:", args.eml)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "mode",
        choices=[
            "init",
            "doctor",
            "demo",
            "test",
            "collect",
            "supplement",
            "render",
            "history",
            "reserve",
            "record",
            "failed",
            "candidates",
        ],
    )
    parser.add_argument("file", nargs="?")
    parser.add_argument("--weekly", action="store_true")
    parser.add_argument("--end")
    parser.add_argument("--retry", action="store_true")
    parser.add_argument("--eml", type=Path)
    parser.add_argument("--provider")
    parser.add_argument("--message-id")
    parser.add_argument("--error")
    parser.add_argument("--verified-sender")
    parser.add_argument("--approved-once", action="store_true")
    parser.add_argument("--mail-problem", choices=["disconnected", "unavailable", "no-html"])
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--mcp", choices=["connected", "unavailable"])
    args = parser.parse_args()
    if args.mode == "reserve":
        from mailcheck import status

        if status(SETTINGS, args.provider, args.verified_sender, args.mail_problem) != "verified":
            parser.error("Verify the configured sending account and HTML capability first")
        if SETTINGS["delivery"] != "automatic" and not args.approved_once:
            parser.error("One-time approval required")
    if args.mode != "doctor" and (args.live or args.mcp):
        parser.error("Live diagnostics are only available with doctor")
    if os.getenv("RUN_WATCH_TEST_DIR") and args.mode in ("reserve", "failed", "record"):
        parser.error("Delivery operations are disabled during tests")
    if args.mode == "doctor":
        command = [sys.executable, "-B", str(ROOT / "scripts/doctor.py")]
        if args.live:
            command.append("--live")
        for key in ("mcp", "provider", "verified_sender", "mail_problem"):
            if value := getattr(args, key):
                command.extend(["--" + key.replace("_", "-"), value])
        subprocess.run(command, check=True)
        return
    if (
        args.mode not in ("init", "doctor", "demo", "collect", "history", "candidates")
        and not args.file
    ):
        parser.error("Provide a JSON path or an edition ID")
    if args.mode in ("render", "test", "demo"):
        return render_issue(args)
    with closing(connect()) as db:
        if args.mode == "init":
            print(DB)
        elif args.mode == "history":
            print(json.dumps(sorted(history(db))))
        elif args.mode in ("reserve", "failed", "record"):
            print(
                delivery(
                    db,
                    int(args.file),
                    args.mode,
                    args.provider,
                    args.message_id,
                    args.error,
                )
                or args.mode
            )
        elif args.mode == "supplement":
            supplement(db, read(Path(args.file)))
        else:
            end = cutoff(args.end)
            if args.mode == "collect" and not args.weekly:
                cached = db.execute(
                    "SELECT status FROM collections WHERE window_end=?", (end,)
                ).fetchone()
                if not cached or (args.retry and cached["status"] != "completed"):
                    started = now()
                    output = subprocess.check_output(
                        [sys.executable, "-B", str(ROOT / "scripts/feeds.py"), end]
                    )
                    store_collection(db, json.loads(output), started)
            data = candidates(db, end, args.weekly)
            if args.mode == "collect":
                data["count"] = len(data.pop("items"))
            print(json.dumps(data, ensure_ascii=False))


if __name__ == "__main__":
    main()
