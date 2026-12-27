"""Read the public catalogue from the installed skill. Write JSON on stdout."""

import concurrent.futures
import json
import re
import subprocess
import argparse
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

parser = argparse.ArgumentParser()
parser.add_argument(
    "end", nargs="?", type=datetime.fromisoformat, default=datetime.now(timezone.utc)
)
parser.add_argument("--weekly", action="store_true")
parser.add_argument(
    "--retry", type=Path, help="Reuse successful feeds from an earlier JSON run"
)
args = parser.parse_args()
end = args.end
if not end.tzinfo:
    raise ValueError("Provide a timezone")
end = end.astimezone(timezone.utc)
start = end - timedelta(days=7 if args.weekly else 1)
catalogue = (Path(__file__).resolve().parents[1] / "sources/catalogue.md").read_text(
    encoding="utf-8"
)
section = catalogue.split("## Public feeds")[1].split("## People")[0]
urls = {
    u: n
    for n, u in re.findall(r"\[([^\]]+)\]\((https://[^)]+)\)", section)
    if not u.startswith(
        ("https://www.youtube.com/@", "https://www.youtube.com/channel/")
    )
}


for line in section.splitlines():
    if "youtube.com/feeds/" in line:
        links = re.findall(r"\[([^\]]+)\]\((https://[^)]+)\)", line)
        if len(links) == 2 and links[1][1] in urls:
            urls[links[1][1]] = links[0][0]

cached = {}
if args.retry:
    previous = json.loads(args.retry.read_text())
    start, end = (datetime.fromisoformat(previous[k]) for k in ("start", "end"))
    if end - start != timedelta(days=7 if args.weekly else 1):
        parser.error("Use the original daily or weekly mode")
    cached = {f["url"]: f for f in previous["feeds"] if not f.get("error")}


def read(url):
    if url in cached:
        return cached[url]
    result = dict(source=urls[url], url=url, entries=[], undated=0, future=0)
    try:
        raw = subprocess.check_output(
            [
                "curl",
                "-fsSL",
                "--compressed",
                "--proto",
                "=https",
                "--max-time",
                "15",
                "--max-filesize",
                "15000000",
                url,
            ],
            stderr=subprocess.PIPE,
        )
        tree = ET.fromstring(raw)
        for node in tree.iter():
            node.tag = node.tag.split("}")[-1]
        if "youtube.com/feeds/" in url:
            result["source"] = tree.findtext("author/name") or tree.findtext("title")
        items = tree.findall(".//item") + tree.findall(".//entry")
        if not items:
            raise ValueError("No items")
        for item in items:
            field = next(
                (
                    key
                    for key in ("published", "pubDate", "date", "updated")
                    if item.findtext(key)
                ),
                None,
            )
            stamp = item.findtext(field) if field else ""
            try:
                try:
                    date = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                except ValueError:
                    if url == "https://www.francenum.gouv.fr/flux-rss-principal":
                        date = datetime.strptime(stamp, "%d/%m/%Y - %H:%M").replace(
                            tzinfo=ZoneInfo("Europe/Paris")
                        )
                    else:
                        date = parsedate_to_datetime(stamp)
                if date.tzinfo is None:
                    raise ValueError("No timezone")
            except (TypeError, ValueError, OverflowError):
                result["undated"] += 1
                continue
            if date > end:
                result["future"] += 1
            if start < date <= end:
                link = next(
                    (
                        x.text or x.get("href")
                        for x in item.findall("link")
                        if x.get("rel", "alternate") == "alternate"
                    ),
                    None,
                )
                result["entries"].append(
                    dict(
                        date=date.isoformat(),
                        date_kind="updated" if field == "updated" else "published",
                        title=item.findtext("title"),
                        url=link,
                    )
                )
    except (subprocess.CalledProcessError, ET.ParseError, ValueError) as exc:
        result["error"] = (
            exc.stderr.decode(errors="replace").strip()[:250]
            if isinstance(exc, subprocess.CalledProcessError) and exc.stderr
            else str(exc)
        )
    return result


with concurrent.futures.ThreadPoolExecutor(2 if args.retry else 7) as pool:
    print(
        json.dumps(
            dict(
                start=start.isoformat(),
                end=end.isoformat(),
                feeds=list(pool.map(read, urls)),
            ),
            ensure_ascii=False,
        )
    )
