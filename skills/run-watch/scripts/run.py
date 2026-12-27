"""Portable entry point for collection, offline demos and rendering."""

import sys

sys.dont_write_bytecode = True
import argparse, subprocess, json, os, re
from datetime import datetime, timezone
from pathlib import Path
from settings import TOPICS, SETTINGS, ROOT, OUTPUT, preview_path, read


def command(name, *args, cwd=None, stdout=None):
    subprocess.run(
        [sys.executable, "-B", str(ROOT / "scripts" / name), *args],
        check=True,
        cwd=cwd,
        stdout=stdout,
    )


def history():
    result = set()
    for file in OUTPUT.glob("*/published.json"):
        result.update(read(file)["urls"])
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "mode", choices=["doctor", "demo", "collect", "render", "history", "record"]
    )
    parser.add_argument("file", nargs="?", type=Path)
    parser.add_argument("--weekly", action="store_true")
    parser.add_argument("--retry", type=Path)
    args = parser.parse_args()
    if args.mode == "doctor":
        command("doctor.py")
        return
    if args.mode == "history":
        print(json.dumps(sorted(history())))
        return
    if args.mode in ("render", "record") and not args.file:
        parser.error("Pass issue.json or a confirmed edition directory")
    if args.mode == "record":
        folder = args.file.resolve()
        if folder.parent != OUTPUT or not (folder / "edition.json").is_file():
            parser.error("Expected a live render directory")
        with (folder / "published.json").open("x", encoding="utf-8") as f:
            json.dump(read(folder / "edition.json"), f)
        return
    folder = OUTPUT / (
        datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + args.mode
    )
    folder.mkdir(parents=True, mode=0o700)
    print("Run:", folder, flush=True)
    if args.mode == "collect":
        opts = ["--weekly"] if args.weekly else []
        if args.retry:
            opts += ["--retry", str(args.retry.resolve())]
        file = folder / "feeds.json"
        with file.open("x", encoding="utf-8") as f:
            command("feeds.py", *opts, stdout=f)
        data = read(file)
        seen = history()
        entries = {}
        errors = []
        for feed in data["feeds"]:
            if feed.get("error"):
                errors.append([feed["source"], feed["error"]])
            for item in feed["entries"]:
                url = item.get("url")
                if not url or not url.startswith("https://"):
                    continue
                entries.setdefault(
                    url,
                    dict(
                        item,
                        topic=feed.get("topic", ""),
                        source=feed["source"],
                        previously_published=url in seen,
                    ),
                )
        (folder / "candidates.json").write_text(
            json.dumps(
                dict(end=data["end"], errors=errors, items=list(entries.values())),
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        print(len(entries), "unique URLs,", len(errors), "failed feeds")
        return
    demo = args.mode == "demo"
    file = ROOT / "examples/demo.json" if demo else args.file.resolve()
    data = read(file)
    if demo and SETTINGS["mode"] != "provided":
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
        parser.error("Examples are restricted to demo mode")
    from render import render

    os.chdir(folder)
    render(data, demo, image_dir=file.parent)
    if not demo:
        from email.parser import BytesParser
        from email.policy import default
        from html import unescape

        html = (
            BytesParser(policy=default)
            .parsebytes((folder / "digest.eml").read_bytes())
            .get_body(("html",))
            .get_content()
        )
        urls = [unescape(x) for x in re.findall(r'<a [^>]*href="([^"]+)"', html)]
        (folder / "edition.json").write_text(
            json.dumps(dict(end=data["window_end"], urls=urls)), encoding="utf-8"
        )
    print("Preview:", preview_path())


if __name__ == "__main__":
    main()
