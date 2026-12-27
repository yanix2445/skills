from email.message import EmailMessage
from email.parser import BytesParser
from email.policy import SMTP, default
from pathlib import Path
from base64 import b64encode
from html import escape
import json, sys, re

sys.dont_write_bytecode = True
from settings import TOPICS, SETTINGS, preview_path
from scoring import select, duration
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


# Noir et corail. The email uses sRGB fallbacks, the browser preview adds OKLCH.
PREVIEW_COLORS = {
    "#101113": "oklch(17.7392% 0.004416 264.46)",
    "#2c2d30": "oklch(29.7319% 0.005579 271.23)",
    "#404144": "oklch(37.5434% 0.005256 271.28)",
    "#804f49": "oklch(48.1740% 0.067425 27.40)",
    "#e29b90": "oklch(75.6210% 0.087349 29.02)",
    "#ff9987": "oklch(78.4539% 0.125950 30.82)",
    "#abacb1": "oklch(74.5141% 0.007202 277.13)",
    "#bbbcc0": "oklch(79.5620% 0.005707 274.95)",
    "#ffa294": "oklch(80.2151% 0.113277 29.08)",
    "#c8c9cd": "oklch(83.6294% 0.005635 274.95)",
    "#d8d8dc": "oklch(88.3398% 0.005432 286.29)",
    "#e2e2e4": "oklch(91.3362% 0.002691 286.35)",
    "#f1f1f3": "oklch(95.8712% 0.002659 286.35)",
    "#f5f5f6": "oklch(97.0432% 0.001325 286.38)",
}
COLOR_DECLARATION = re.compile(
    r'((?:color|background|background-color|outline|border-top|border-bottom):[0-9px solid]*)(#[a-f0-9]{6})(?=[;"}])'
)


def preview_colors(match):
    prop, color = match.groups()
    if color not in PREVIEW_COLORS:
        return match.group()
    return f"{prop}{color};{prop}{PREVIEW_COLORS[color]}"


def stamp(meta):
    dt = datetime.fromisoformat(meta["date"].replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("Source timestamp requires an explicit timezone")
    dt = dt.astimezone(ZoneInfo(SETTINGS["timezone"]))
    month = "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split()[
        dt.month - 1
    ]
    prefix = {"published": "", "updated": "Mis à jour le "}[meta["date_kind"]]
    return f"{prefix}{dt.day} {month} {dt.year} à {dt:%H:%M}"


from string import Template
from urllib.parse import urlsplit

template = (Path(__file__).resolve().parents[1] / "assets/newsletter.html").read_text()
blocks = {
    name: Template(content.strip())
    for name, content in re.findall(
        r"<!-- block (\w+) -->\n(.*?)(?=<!-- block |\Z)", template, re.S
    )
}


def block(name, **values):
    return blocks[name].substitute(values)


def render(issue, demo=False, image_dir=None):
    subject = SETTINGS["weekly" if issue.get("weekly") else "daily"]
    headline = issue.get("headline", "").strip()
    if not headline:
        raise ValueError(
            "Provide an editorial headline summarizing the selected stories"
        )
    stories = issue["stories"]
    if type(issue.get("weekly", False)) is not bool:
        raise ValueError("Invalid weekly flag")
    if not demo:
        end = datetime.fromisoformat(issue["window_end"].replace("Z", "+00:00"))
        if end.tzinfo is None:
            raise ValueError("Missing timezone on collection window")
        end = end.astimezone(timezone.utc)
        start = end - timedelta(days=7 if issue.get("weekly") else 1)
    for row in stories:
        if len(row) != 8:
            raise ValueError("Expected eight story fields")
        url = row[-1]
        if (
            not url.startswith("https://")
            or not urlsplit(url).hostname
            or any(c.isspace() for c in url)
        ):
            raise ValueError("Invalid source URL")
        if not row[0].strip() or not row[1].strip() or not row[5].strip():
            raise ValueError("Missing topic, title or source")
        if row[0] not in TOPICS:
            raise ValueError("Unknown newsletter section: " + row[0])
        meta = issue["timestamps"][url]
        if not (demo and meta.get("example")):
            stamp(meta)
            if (
                not demo
                and not start
                < datetime.fromisoformat(meta["date"].replace("Z", "+00:00"))
                <= end
            ):
                raise ValueError(f"Outside the collection window: {url}")
    stories = select(stories, issue["ratings"], issue.get("weekly", False))
    if not stories:
        raise ValueError("No verified stories")
    minutes = (duration(stories) + 59) // 60
    reading = f"{len(stories)} sujet{'s' if len(stories) > 1 else ''} · ≈ {minutes} min"
    for row in stories:
        if not row[-1].startswith("https://") or (row[3] and not 2 <= len(row[3]) <= 3):
            raise ValueError("Check story")
    h = block(
        "header",
        HEADLINE=escape(headline),
        DATE=escape(issue["date"]),
        READING=reading,
        SUBJECT=escape(subject),
        BRAND=escape(SETTINGS["brand"]),
        PREVIEW=escape(issue["preview"]),
    )
    plain = f"{subject} · {reading}\n{headline}\n{issue['date']}\n"
    md = (
        "# "
        + headline
        + "\n\n"
        + subject
        + " · "
        + issue["date"]
        + " · "
        + SETTINGS["timezone"]
        + "\n"
    )
    images = []
    groups = {}
    for story in stories:
        groups.setdefault(story[0], []).append(story)
    ordered = [story for group in groups.values() for story in group]
    previous = None
    for i, (section, title, desc, points, img, src, label, url) in enumerate(ordered):
        timestamp = (
            "Exemple pratique"
            if demo and issue["timestamps"][url].get("example")
            else stamp(issue["timestamps"][url])
        )
        source_name = escape(src)
        src += " · " + timestamp
        if section != previous:
            md += "\n## " + section + "\n"
        if points:
            md += (
                "\n### ["
                + title
                + "]("
                + url
                + ")\n\n"
                + src
                + "\n\n"
                + desc
                + "\n\n"
                + "".join("- " + x + "\n" for x in points)
            )
        else:
            md += (
                "\n- ["
                + title
                + "]("
                + url
                + ") · "
                + src
                + (" — " + desc if desc else "")
                + "\n"
            )
        u = escape(url)
        original = (title, desc, points, src, label)
        title, desc, points, src, label = (
            escape(title),
            escape(desc),
            list(map(escape, points)),
            escape(src),
            escape(label),
        )

        separator = (
            "<br>" if issue["timestamps"][url].get("date_kind") == "updated" else " · "
        )
        src = block(
            "byline",
            source=source_name,
            separator=separator,
            timestamp=escape(timestamp),
        )
        if section != previous:
            h += block("section", section=escape(section))
            plain += "\n" + section.upper() + "\n"
            previous = section
        else:
            h += block("separator")
        if not points:
            summary = block("summary", desc=desc) if desc else ""
            h += block(
                "compact",
                src=src,
                u=u,
                size=19 if desc else 17,
                title=title,
                summary=summary,
            )
            title, desc, _, src, _ = original
            plain += f"\n{src} · {title} — {url}\n" + (desc + "\n" if desc else "")
            previous = section
            continue
        image = (image_dir or Path.cwd()) / img
        if Path(img).name != img or image.is_symlink():
            raise ValueError("Local image filename expected")
        data = image.read_bytes()
        if not data.startswith((b"\x89PNG", b"\xff\xd8")):
            raise ValueError("Image format")

        mime = "png" if data.startswith(b"\x89PNG") else "jpeg"
        cid = f"news{i}@watch.invalid"
        images.append((cid, mime, data))
        bullets = "".join(block("bullet", b=b) for b in points)
        h += block(
            "detailed",
            src=src,
            u=u,
            title=title,
            alt=source_name.split(" ·")[0],
            cid=cid,
            desc=desc,
            bullets=bullets,
        )
        title, desc, points, src, label = original
        plain += (
            "\nSource · "
            + src
            + "\n"
            + title
            + " — "
            + url
            + "\n"
            + desc
            + "\n"
            + "\n".join("• " + b for b in points)
            + "\n"
        )
    h += block(
        "footer",
        FOOTER=escape(SETTINGS["footer"]),
        SIGNATURE=escape(SETTINGS["signature"]),
    )
    plain += (
        "\n"
        + " · ".join(filter(None, [SETTINGS["footer"], SETTINGS["signature"]]))
        + "\n"
    )
    m = EmailMessage(policy=SMTP)
    if SETTINGS["sender"]:
        m["From"] = SETTINGS["sender"]
    if not demo and SETTINGS["recipient"]:
        m["To"] = SETTINGS["recipient"]
    m["Subject"] = ("[Démo] " if demo else "") + subject
    m.set_content(plain)
    m.add_alternative(h, subtype="html")
    part = m.get_payload()[-1]
    for cid, mime, data in images:
        part.add_related(
            data,
            maintype="image",
            subtype=mime,
            cid="<" + cid + ">",
            disposition="inline",
        )
        h = h.replace(
            "cid:" + cid, "data:image/" + mime + ";base64," + b64encode(data).decode()
        )
    mail = m.as_bytes()
    check = BytesParser(policy=default).parsebytes(mail)
    html = check.get_body(("html",)).get_content()
    if re.findall(r'<a [^>]*href="([^"]+)"', html) != [
        escape(row[-1]) for row in ordered
    ]:
        raise ValueError("Expected exactly one title link per story")
    if html.count("cid:") != len(images) or sum(
        part.get_content_maintype() == "image" for part in check.walk()
    ) != len(images):
        raise ValueError("Missing embedded thumbnail")
    Path("digest.eml").write_bytes(mail)
    Path("digest.md").write_text(md)
    preview = preview_path()
    preview.parent.mkdir(parents=True, exist_ok=True)
    preview.write_text(COLOR_DECLARATION.sub(preview_colors, h))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("issue", type=Path)
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Label illustrative content and omit the recipient",
    )
    args = parser.parse_args()
    render(json.loads(args.issue.read_text()), args.demo)
