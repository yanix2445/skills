"""Private per-profile archive. The device-wide Treg ledger stays separate."""

import json
import sqlite3
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit
from settings import OUTPUT, SETTINGS, PROFILE, read

ZONE = ZoneInfo(SETTINGS["timezone"])
DB = OUTPUT / ".data/watch.sqlite3"
SCHEMA = """
CREATE TABLE IF NOT EXISTS collections(
 id INTEGER PRIMARY KEY, started_at TEXT NOT NULL, finished_at TEXT,
 window_start TEXT NOT NULL, window_end TEXT UNIQUE NOT NULL, status TEXT NOT NULL,
 sources_checked INTEGER DEFAULT 0, articles_found INTEGER DEFAULT 0,
 duplicates INTEGER DEFAULT 0, errors TEXT DEFAULT '[]', treg_cost_microusd INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS articles(
 id INTEGER PRIMARY KEY, collection_id INTEGER REFERENCES collections,
 title TEXT, url TEXT NOT NULL, source TEXT, source_type TEXT, author TEXT,
 published_at TEXT NOT NULL, date_kind TEXT NOT NULL, collected_at TEXT NOT NULL,
 topic TEXT, language TEXT, description TEXT, summary TEXT, image_url TEXT,
 score INTEGER, score_details TEXT, fingerprint TEXT NOT NULL UNIQUE, related_sources TEXT);
CREATE INDEX IF NOT EXISTS by_publication ON articles(published_at);
CREATE TABLE IF NOT EXISTS newsletters(
 id INTEGER PRIMARY KEY, type TEXT NOT NULL, edition_date TEXT NOT NULL,
 window_start TEXT NOT NULL, window_end TEXT NOT NULL, subject TEXT NOT NULL,
 headline TEXT NOT NULL, reading_time_seconds INTEGER, article_count INTEGER,
 content_json TEXT NOT NULL, markdown_path TEXT UNIQUE, html_path TEXT UNIQUE,
 created_at TEXT NOT NULL, status TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS newsletter_articles(
 newsletter_id INTEGER REFERENCES newsletters, article_id INTEGER REFERENCES articles,
 position INTEGER NOT NULL, format TEXT NOT NULL, PRIMARY KEY(newsletter_id,article_id),
 UNIQUE(newsletter_id,position));
CREATE TABLE IF NOT EXISTS deliveries(
 id INTEGER PRIMARY KEY, newsletter_id INTEGER NOT NULL UNIQUE REFERENCES newsletters,
 recipient TEXT, sender TEXT, provider TEXT, status TEXT NOT NULL, sent_at TEXT,
 message_id TEXT, attempts INTEGER NOT NULL, error TEXT, idempotency_key TEXT NOT NULL UNIQUE);
"""


def connect():
    for name in (".data", "daily", "weekly"):
        (OUTPUT / name).mkdir(parents=True, mode=0o700, exist_ok=True)
    if DB.resolve() == Path(SETTINGS["ledger"]).expanduser().resolve():
        raise ValueError("Choose a separate budget ledger")
    db = sqlite3.connect(DB, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript(SCHEMA)
    return db


def stamp(value):
    dt = datetime.fromisoformat(value) if isinstance(value, str) else value
    if dt.tzinfo is None:
        raise ValueError("Timezone required")
    return dt.astimezone(timezone.utc).isoformat()


def now():
    return stamp(datetime.now(timezone.utc))


def window(end, weekly=False):
    local = datetime.fromisoformat(stamp(end)).astimezone(ZONE)
    return stamp(local - timedelta(days=7 if weekly else 1)), stamp(local)


def encode(data):
    return json.dumps(data, ensure_ascii=False, allow_nan=False)


def history(db):
    urls = {
        r[0]
        for r in db.execute("""SELECT DISTINCT a.url FROM articles a
       JOIN newsletter_articles n ON n.article_id=a.id JOIN deliveries d ON
       d.newsletter_id=n.newsletter_id WHERE d.status='sent'""")
    }
    for path in OUTPUT.glob("*/published.json"):
        urls.update(read(path)["urls"])
    return urls


def article(db, item, collection=None):
    url = item["url"]
    if not url.startswith("https://") or not urlsplit(url).hostname:
        raise ValueError("Expected HTTPS article")
    date = stamp(item["date"])
    fingerprint = sha256((url + "\n" + date).encode()).hexdigest()
    existing = db.execute(
        "SELECT id,collection_id FROM articles WHERE fingerprint=?", (fingerprint,)
    ).fetchone()
    if existing:
        if collection and not existing["collection_id"]:
            db.execute(
                "UPDATE articles SET collection_id=? WHERE id=?",
                (collection, existing["id"]),
            )
        return existing["id"], False
    cur = db.execute(
        """INSERT INTO articles(collection_id,title,url,source,source_type,author,
    published_at,date_kind,collected_at,topic,language,description,summary,image_url,fingerprint,related_sources)
    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            collection,
            item.get("title"),
            url,
            item["source"],
            item.get("source_type", "web"),
            item.get("author"),
            date,
            item.get("date_kind", "published"),
            now(),
            item.get("topic"),
            item.get("language"),
            (item.get("description") or "")[:1000],
            item.get("summary"),
            item.get("image_url"),
            fingerprint,
            encode(item.get("related_sources", [])),
        ),
    )
    return cur.lastrowid, True


def store_collection(db, data, started):
    start, end = window(data["end"])
    if data["profile"] != PROFILE or stamp(data["start"]) != start:
        raise ValueError("Wrong profile or window")
    feeds = data["feeds"]
    errors = [[f["source"], f["error"]] for f in feeds if f.get("error")]
    status = (
        "completed"
        if not errors
        else ("failed" if len(errors) == len(feeds) else "partial")
    )
    with db:
        db.execute(
            """INSERT INTO collections(started_at,window_start,window_end,status)
          VALUES(?,?,?,?) ON CONFLICT(window_end) DO NOTHING""",
            (started, start, end, status),
        )
        cid = db.execute(
            "SELECT id FROM collections WHERE window_end=?", (end,)
        ).fetchone()[0]
        seen = set()
        found = 0
        for feed in feeds:
            for item in feed["entries"]:
                url = item.get("url") or ""
                if not url.startswith("https://") or not urlsplit(url).hostname:
                    continue
                if not start < stamp(item["date"]) <= end:
                    continue
                found += 1
                aid, _ = article(
                    db,
                    dict(
                        item,
                        source=feed["source"],
                        topic=feed.get("topic"),
                        source_type="youtube"
                        if "youtube.com/feeds/" in feed["url"]
                        else "feed",
                    ),
                    cid,
                )
                seen.add(aid)
        db.execute(
            """UPDATE collections SET finished_at=?,status=?,sources_checked=?,
          articles_found=?,duplicates=?,errors=? WHERE id=?""",
            (now(), status, len(feeds), found, found - len(seen), encode(errors), cid),
        )


def supplement(db, data):
    # A full coverage snapshot for this cutoff, not an incremental bill.
    start, end = window(data["end"])
    row = db.execute("SELECT id FROM collections WHERE window_end=?", (end,)).fetchone()
    if not row or data.get("profile") != PROFILE:
        raise ValueError("Unknown daily collection")
    cost = data.get("treg_cost_microusd")
    if cost is not None and (type(cost) != int or cost < 0):
        raise ValueError("Invalid cost")
    with db:
        for item in data["items"]:
            if not start < stamp(item["date"]) <= end:
                raise ValueError("Outside daily window")
            article(db, item, row[0])
        db.execute(
            """UPDATE collections SET treg_cost_microusd=coalesce(?,treg_cost_microusd),
          articles_found=(SELECT count(*) FROM articles WHERE collection_id=?)+duplicates WHERE id=?""",
            (cost, row[0], row[0]),
        )


def candidates(db, end, weekly=False):
    start, end = window(end, weekly)
    seen = history(db)
    rows = db.execute(
        """SELECT id,title,url,source,source_type,published_at AS date,date_kind,
      topic,description,summary,score FROM articles WHERE published_at>? AND published_at<=?
      ORDER BY published_at DESC,id""",
        (start, end),
    )
    periods = []
    cutoff = end
    for _ in range(7 if weekly else 1):
        row = db.execute(
            "SELECT id,status,errors FROM collections WHERE window_end=?", (cutoff,)
        ).fetchone()
        periods.append(
            dict(
                end=cutoff,
                status=row["status"] if row else "missing",
                errors=json.loads(row["errors"]) if row else [],
            )
        )
        cutoff = window(cutoff)[0]
    return dict(
        profile=PROFILE,
        start=start,
        end=end,
        collections=periods,
        items=[dict(r, previously_published=r["url"] in seen) for r in rows],
    )


def archive(db, data, result):
    weekly = data.get("weekly", False)
    start, end = window(data["window_end"], weekly)
    local = datetime.fromisoformat(end).astimezone(ZONE)
    kind = "weekly" if weekly else "daily"
    key = local.strftime("%G-W%V" if weekly else "%Y-%m-%d")
    base = OUTPUT / kind / key
    md, html = base.with_suffix(".md"), base.with_suffix(".html")
    with db:
        db.execute("BEGIN IMMEDIATE")
        old = db.execute(
            "SELECT id,content_json FROM newsletters WHERE html_path=?",
            (str(html.relative_to(OUTPUT)),),
        ).fetchone()
        if old and json.loads(old["content_json"]) != data:
            raise ValueError(
                "Edition already archived. Keep the original and use test for revisions."
            )
        if old:
            if not (md.is_file() and html.is_file()):
                raise ValueError("Incomplete archive")
            if (
                md.read_text(encoding="utf-8") != result["markdown"]
                or html.read_text(encoding="utf-8") != result["html"]
            ):
                raise ValueError("Current rendering differs from the archived edition")
            return old["id"], md, html
        if md.exists() or html.exists():
            raise FileExistsError(base)
        nid = db.execute(
            """INSERT INTO newsletters(type,edition_date,window_start,window_end,
        subject,headline,reading_time_seconds,article_count,content_json,markdown_path,html_path,created_at,status)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                kind,
                local.date().isoformat(),
                start,
                end,
                result["subject"],
                data["headline"],
                result["seconds"],
                len(result["ordered"]),
                encode(data),
                str(md.relative_to(OUTPUT)),
                str(html.relative_to(OUTPUT)),
                now(),
                "generated",
            ),
        ).lastrowid
        ids = {}
        for story, rating in zip(data["stories"], data["ratings"]):
            topic, title, summary, _, _, source, _, url = story
            meta = data["timestamps"][url]
            if url in ids:
                continue
            date = stamp(meta["date"])
            c = db.execute(
                "SELECT id FROM collections WHERE window_start<? AND window_end>=? ORDER BY window_end LIMIT 1",
                (date, date),
            ).fetchone()
            aid, _ = article(
                db,
                dict(meta, url=url, title=title, source=source, topic=topic),
                c[0] if c else None,
            )
            ids[url] = aid
            db.execute(
                """UPDATE articles SET topic=?,summary=?,score=?,score_details=?
                WHERE id=?""",
                (topic, summary, sum(rating["points"]), encode(rating), aid),
            )
        for pos, row in enumerate(result["ordered"], 1):
            tier = "full" if row[3] else "short" if row[2] else "brief"
            db.execute(
                "INSERT INTO newsletter_articles VALUES(?,?,?,?)",
                (nid, ids[row[-1]], pos, tier),
            )
        for path, content in ((md, result["markdown"]), (html, result["html"])):
            with path.open("x", encoding="utf-8") as file:
                file.write(content)
    return nid, md, html


def delivery(db, nid, action, provider, message_id, error):
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT * FROM deliveries WHERE newsletter_id=?", (nid,)
        ).fetchone()
        if action == "reserve":
            if row and row["status"] != "failed":
                raise ValueError("Delivery pending or already confirmed")
            if row and (row["recipient"], row["sender"], row["provider"]) != (
                SETTINGS["recipient"],
                SETTINGS["sender"],
                provider,
            ):
                raise ValueError("Delivery identity changed")
            key = sha256(
                f"{PROFILE}:{nid}:{SETTINGS['recipient']}".encode()
            ).hexdigest()
            if not SETTINGS["recipient"] or not SETTINGS["sender"] or not provider:
                raise ValueError("Missing recipient, sender or provider")
            db.execute(
                """INSERT INTO deliveries(newsletter_id,recipient,sender,provider,status,attempts,idempotency_key)
              VALUES(?,?,?,?,'pending',1,?) ON CONFLICT(newsletter_id) DO UPDATE SET
              status='pending',attempts=attempts+1,error=NULL""",
                (nid, SETTINGS["recipient"], SETTINGS["sender"], provider, key),
            )
            return db.execute(
                "SELECT idempotency_key FROM deliveries WHERE newsletter_id=?", (nid,)
            ).fetchone()[0]
        if not row or row["status"] != "pending":
            raise ValueError("No outstanding delivery")
        if action == "record" and message_id:
            db.execute(
                "UPDATE deliveries SET status='sent',message_id=?,sent_at=? WHERE newsletter_id=?",
                (message_id, now(), nid),
            )
            db.execute("UPDATE newsletters SET status='sent' WHERE id=?", (nid,))
        elif action == "failed" and error:
            db.execute(
                "UPDATE deliveries SET status='failed',error=? WHERE newsletter_id=?",
                (error[:500], nid),
            )
        else:
            raise ValueError("Provide confirmed message ID or failure reason")
