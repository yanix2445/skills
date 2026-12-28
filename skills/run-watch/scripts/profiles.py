"""Read-only previews by default. Persist only explicitly confirmed local drafts."""

import argparse, json, os
from pathlib import Path
from catalogue import load
from settings import HOME, ROOT, configure, profile_path, read


def show(data):
    print(json.dumps(data, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action", choices=["setup", "settings", "sources", "topics", "list", "import"]
    )
    parser.add_argument("name", nargs="?", default="default")
    parser.add_argument("--draft", type=Path)
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    if args.action == "import":
        rows = load(args.name)
        return show(
            dict(
                sources=rows,
                topics=list(dict.fromkeys(r["topic"] for r in rows if r["topic"])),
            )
        )
    if args.action == "list":
        return show(
            ["default"]
            + sorted(p.parent.name for p in (HOME / "profiles").glob("*/settings.json"))
        )
    path = profile_path(args.name)
    exists = path.is_file()
    if args.action == "setup" and not args.draft:
        return show(
            dict(
                profile=args.name,
                configured=exists,
                choices=["provided", "custom", "personal"],
            )
        )
    if not exists and args.action != "setup" and args.name != "default":
        parser.error("Run setup first")
    values = read(path) if exists else {}
    if args.draft:
        patch = read(args.draft)
        if not isinstance(patch, dict):
            parser.error("Expected a JSON object")
        allowed = set(read(ROOT / "config/settings.json")) | {
            "sources",
            "exclude",
            "topics",
            "scoring",
        }
        if set(patch) - allowed:
            parser.error("Unknown fields: " + str(set(patch) - allowed))
        if args.action == "setup" and "mode" not in patch:
            parser.error("Choose a mode")
        if "mode" in patch and patch["mode"] != values.get("mode", "provided"):
            for key in (
                "sources",
                "exclude",
                "topics",
                "scoring",
                "interests",
                "discovery",
            ):
                values.pop(key, None)
        if values.get("delivery") == "automatic" and any(
            key in patch and patch[key] != values.get(key)
            for key in ("sender", "recipient", "provider", "daily", "weekly")
        ):
            values["delivery"] = "manual"
        values.update(patch)
    cfg, rules, topics, sources = configure(values, args.name)
    if args.save:
        if not args.draft:
            parser.error("Missing draft")
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        Path(cfg["output"]).expanduser().mkdir(mode=0o700, parents=True, exist_ok=True)
        tmp = path.with_suffix(".json." + str(os.getpid()))
        with os.fdopen(
            os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w"
        ) as f:
            json.dump(values, f, ensure_ascii=False, indent=2)
            f.write("\n")
        tmp.replace(path)
    if args.action == "sources":
        return show(sources)
    if args.action == "topics":
        return show(topics)
    public = {
        k: cfg[k]
        for k in (
            "mode",
            "output",
            "daily",
            "weekly",
            "brand",
            "signature",
            "footer",
            "timezone",
            "treg",
            "paid",
            "delivery",
            "provider",
            "sender",
            "recipient",
            "interests",
            "discovery",
        )
    }
    show(
        dict(
            profile=args.name,
            configured=path.exists(),
            exclude=cfg.get("exclude", []),
            settings=public,
            topics=topics,
            scoring=rules,
            count=len(sources),
        )
    )


if __name__ == "__main__":
    main()
