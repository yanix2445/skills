"""Normalise local catalogues. Never fetch imported links during setup."""

import csv
import io
import json
import re
import ipaddress
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[([^\]]+)\]\((https://[^)]+)\)")


def source(row):
    url = row["url"].strip()
    parsed = urlsplit(url)
    host = parsed.hostname
    if (
        parsed.scheme != "https"
        or not host
        or parsed.username is not None
        or any(c.isspace() or c in "{}\\" for c in url)
        or host.rstrip(".").endswith((".local", ".localhost"))
        or "." not in host
    ):
        raise ValueError(f"Public HTTPS URL required for {row.get('name', 'source')}")
    try:
        addr = ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        if not addr.is_global:
            raise ValueError("Private address")
    kind = (row.get("type") or "feed").strip().lower()
    if kind in ("rss", "atom", "xml"):
        kind = "feed"
    if kind not in ("feed", "web", "social", "youtube"):
        raise ValueError(f"Unknown source type {kind}")
    return dict(
        name=(row.get("name") or host).strip(),
        url=url,
        type=kind,
        topic=(row.get("topic") or "").strip(),
    )


def markdown(text, bundled=False):
    kind, topic = "web" if bundled else "feed", ""
    for line in text.splitlines():
        if line.startswith("#"):
            heading = line.lstrip("# ").strip()
            if bundled:
                if heading == "Public feeds":
                    kind = "feed"
                if heading == "People to monitor":
                    kind = "social"
            elif heading.lower() in ("web", "social", "feed", "youtube", "rss", "atom"):
                kind = heading.lower()
                topic = ""
            else:
                topic = heading
            continue
        links = LINK.findall(line)
        for name, url in links:
            if "youtube.com/feeds/" in url and len(links) > 1:
                name = links[0][0]
            category = kind
            if re.match(r"https://(www\.)?youtube.com/(@|channel/)", url):
                category = "youtube"
            if bundled and kind == "social" and line.startswith("|"):
                name = line.split("|")[1].strip() + " · " + name
            yield dict(name=name, url=url, type=category, topic=topic)


def load(path):
    path = Path(path)
    text = path.read_text(encoding="utf-8-sig")
    ext = path.suffix.lower()
    if ext == ".json":
        data = json.loads(text)
        rows = data if isinstance(data, list) else data["sources"]
    elif ext == ".csv":
        rows = csv.DictReader(
            io.StringIO(text), delimiter=";" if ";" in text.splitlines()[0] else ","
        )
    elif ext in (".opml", ".xml"):
        if "<!ENTITY" in text.upper():
            raise ValueError("Entities are not supported")

        def outlines(parent, topic=""):
            for node in parent.findall("outline"):
                name = node.get("title") or node.get("text") or ""
                if node.get("xmlUrl"):
                    yield dict(name=name, url=node.get("xmlUrl"), topic=topic)
                yield from outlines(node, name or topic)

        body = ET.fromstring(text).find("body")
        if body is None:
            raise ValueError("Missing OPML body")
        rows = outlines(body)
    elif ext in (".md", ".markdown"):
        rows = markdown(text)
    else:
        raise ValueError("Expected Markdown, JSON, CSV or OPML")
    result = [source(row) for row in rows]
    if not result:
        raise ValueError("No sources found")
    return result


def resolve(config):
    mode = config["mode"]
    if mode not in ("provided", "custom", "personal"):
        raise ValueError("Invalid catalogue mode")
    items = {}
    if mode != "personal":
        text = (ROOT / "sources/catalogue.md").read_text(encoding="utf-8")
        for row in markdown(text, True):
            item = source(row)
            items[item["url"]] = item
    if mode == "provided" and (
        config.get("sources") or config.get("exclude") or config.get("topics")
    ):
        raise ValueError("Select custom mode to edit the supplied catalogue")
    for row in config.get("sources", []):
        item = source(row)
        items[item["url"]] = item
    for url in config.get("exclude", []):
        items.pop(url, None)
    topics = config.get("topics")
    if topics is None and mode != "personal":
        topics = json.loads((ROOT / "config/topics.json").read_text())
    if (
        not items
        or not isinstance(topics, list)
        or not topics
        or any(not isinstance(t, str) or not t.strip() for t in topics)
        or len(set(topics)) != len(topics)
    ):
        raise ValueError("Confirm at least one source and unique newsletter sections")
    for item in items.values():
        if item["topic"] and item["topic"] not in topics:
            raise ValueError("Unconfirmed section: " + item["topic"])
    return topics, list(items.values())
