"""Offline profile, import, collection and email integration tests."""

import json, os, subprocess, sys, tempfile, sqlite3
from pathlib import Path
from email.parser import BytesParser
from email.policy import default
from catalogue import load

home = Path(tempfile.mkdtemp())
scripts = Path(__file__).resolve().parent
env = dict(os.environ, HOME=str(home), PATH=str(home) + os.pathsep + os.environ["PATH"])
for key in ("RUN_WATCH_CONFIG", "RUN_WATCH_PROFILE", "RUN_WATCH_TEST_DIR"):
    env.pop(key, None)


def run(*args, profile="default", fail=False):
    p = subprocess.run(
        [sys.executable, "-B", *args],
        cwd=home,
        env=dict(env, RUN_WATCH_PROFILE=profile),
        capture_output=True,
        text=True,
    )
    assert (p.returncode != 0) == fail, (p.stderr, p.stdout)
    return p.stdout


def profiles(*args, **kwargs):
    return json.loads(run(scripts / "profiles.py", *args, **kwargs) or "null")


def watch(*args, **kwargs):
    return run(scripts / "run.py", *args, **kwargs)


url = "https://example.org/art"
item = dict(name="Musée", topic="Arts", type="feed", url=url)
for ext, text in dict(
    md=f"## Arts\n- [Musée]({url})",
    json=json.dumps([item]),
    csv=f"name,url,type,topic\nMusée,{url},rss,Arts",
    opml=f'<opml><body><outline text="Arts"><outline text="Musée" xmlUrl="{url}"/></outline></body></opml>',
).items():
    path = home / ("sources." + ext)
    path.write_text(text)
    assert load(path) == [item]
draft = home / "draft.json"


def save(name, **cfg):
    draft.write_text(json.dumps(cfg))
    return profiles("setup", name, "--draft", draft, "--save")


assert "Output: " + str(home.resolve() / "Documents/Veilles") in watch("doctor")
assert not profiles("setup", "art")["configured"]
tech = profiles("sources")
assert sum(r["type"] == "feed" for r in tech) == 204
save("mixed", mode="custom", sources=[dict(item, topic="")], exclude=[tech[0]["url"]])
mixed = profiles("sources", "mixed")
assert tech[0] not in mixed and len(mixed) == len(tech)
assert profiles("sources") == tech
cfg = dict(
    mode="personal",
    sources=[item],
    topics=["Arts", "Architecture"],
    brand="Musée & Co",
    daily="Les arts du jour",
    weekly="Sept jours au musée",
    output=str(home / "workspace"),
    treg=False,
    sender="agent@example.org",
    recipient="reader@example.org",
)
draft.write_text(json.dumps(cfg))
assert not profiles("setup", "art", "--draft", draft)["configured"]
cfg["scoring"] = {"limits": [20, 20, 15, 15, 10, 10, 10], "short": 80}
out = Path(save("art", **cfg)["settings"]["output"])
assert profiles("sources", "art") == [item]
assert "disabled" in watch("doctor", profile="art")
demo = Path(watch("demo", profile="art").splitlines()[0][5:])
assert "Architecture" in (demo / "digest.html").read_text()
assert not (out / "digest.html").exists()
archives = []
curl = home / "curl"
curl.write_text("""#!/bin/sh
echo '<rss><channel><item><title>Arts</title><link>https://example.org/1</link><pubDate>2026-12-27T01:00:00Z</pubDate></item></channel></rss>'
""")
curl.chmod(0o700)
data = json.loads(run(scripts / "feeds.py", "2026-12-27T02:00:00Z", profile="art"))
assert (
    len(data["feeds"]) == 1
    and data["feeds"][0]["topic"] == "Arts"
    and data["feeds"][0]["entries"]
)
issue = dict(
    date="27 décembre",
    window_end=data["end"],
    headline="Une exposition",
    preview="Arts",
    stories=[["Arts", "Musée", "Résumé", [], "", "Revue", "", url]],
    timestamps={url: dict(date="2026-12-27T01:00:00Z", date_kind="published")},
    ratings=[dict(points=[15, 12, 10, 10, 9, 8, 7], reason="Essai", short="Résumé")],
)
assert out == home / "workspace/art"
env["RUN_WATCH_TEST_DIR"] = str(home)
watch("collect", "--end", data["end"], profile="art")
assert (home / "test-profiles/art/.data/watch.sqlite3").is_file()
assert not (out / ".data/watch.sqlite3").exists()
assert "Mail headers configured: False Paid routes enabled: False" in watch(
    "doctor", profile="art"
)
watch("reserve", "1", "--provider", "test", profile="art", fail=True)
env.pop("RUN_WATCH_TEST_DIR")
for day in range(21, 28):
    end = f"2026-12-{day}T02:00:00Z"
    watch("collect", "--end", end, profile="art")
    extra = dict(
        profile="art",
        end=end,
        items=[
            dict(
                url=f"https://example.org/{day}",
                source="Revue",
                title="Musée",
                date=end,
            )
        ],
    )
    draft.write_text(json.dumps(extra))
    watch("supplement", draft, profile="art")
    watch("supplement", draft, profile="art")
curl.write_text("#!/bin/sh\ntouch unexpected-network-request\nexit 1\n")
watch("collect", "--end", end, profile="art")
watch("collect", "--weekly", "--end", end, profile="art")
assert not (home / "unexpected-network-request").exists()
week = json.loads(watch("candidates", "--weekly", "--end", end, profile="art"))
assert len(week["items"]) == 8 and len(week["collections"]) == 7
assert all(c["status"] == "completed" for c in week["collections"])
for weekly in (False, True):
    draft.write_text(json.dumps(dict(issue, weekly=weekly)))
    eml = home / f"{weekly}.eml"
    output = watch("render", draft, "--eml", eml, profile="art")
    nid = output.splitlines()[0].split()[-1]
    assert (
        watch("render", draft, profile="art").splitlines()[0] == output.splitlines()[0]
    )
    mail = BytesParser(policy=default).parsebytes(eml.read_bytes())
    html = mail.get_body(("html",)).get_content()
    archive = out / ("weekly/2026-W52.html" if weekly else "daily/2026-12-27.html")
    assert archive.with_suffix(".md").is_file()
    assert cfg["weekly" if weekly else "daily"] in archive.read_text()
    archives.append(archive)
    assert mail["Subject"] == cfg["weekly" if weekly else "daily"]
    assert "Résumé" not in html
    assert "Musée &amp; Co" in html and "Arts" in html
    assert all(
        t not in html
        for t in ("Echo", "Yanis", "Nayra", "Architecture", "Cybersécurité")
    )
assert archives[0] != archives[1] and cfg["daily"] in archives[0].read_text()
assert not (out / "digest.html").exists()
assert url not in watch("history", profile="art")
verified = ["--provider", "gmail", "--verified-sender", cfg["sender"]]
assert "archive-only" in watch("doctor", profile="art")
watch("reserve", nid, *verified, "--approved-once", profile="art", fail=True)
save("art", **cfg, delivery="manual", provider="gmail")
assert "Mail connection: unchecked" in watch("doctor", profile="art")
assert "verified" in watch("doctor", *verified, profile="art")
for problem in ("disconnected", "unavailable", "no-html"):
    assert problem in watch("doctor", "--mail-problem", problem, profile="art")
    watch("reserve", nid, *verified, "--approved-once", "--mail-problem", problem, profile="art", fail=True)
watch("reserve", nid, *verified, profile="art", fail=True)
watch("reserve", nid, *verified, "--approved-once", profile="art")
watch("failed", nid, "--error", "manual simulation", profile="art")
save("art", **cfg, delivery="automatic", provider="gmail")
watch("reserve", nid, "--provider", "gmail", profile="art", fail=True)
watch("reserve", nid, "--provider", "gmail", "--verified-sender", "wrong@example.org", profile="art", fail=True)
watch("reserve", nid, "--provider", "outlook", "--verified-sender", cfg["sender"], profile="art", fail=True)
assert all(path.is_file() for path in archives)
watch("reserve", nid, *verified, profile="art")
watch("reserve", nid, *verified, profile="art", fail=True)
watch("failed", nid, "--error", "test", profile="art")
watch("reserve", nid, *verified, profile="art")
watch("record", nid, "--message-id", "simulated", profile="art")
watch("reserve", nid, *verified, profile="art", fail=True)
with sqlite3.connect(out / ".data/watch.sqlite3") as db:
    assert not db.execute("PRAGMA foreign_key_check").fetchall()
    assert db.execute("SELECT count(*) FROM newsletters").fetchone() == (2,)
    assert db.execute(
        "SELECT count(distinct article_id) FROM newsletter_articles"
    ).fetchone() == (1,)
    assert db.execute("SELECT attempts,status FROM deliveries").fetchone() == (
        3,
        "sent",
    )
    assert db.execute("SELECT count(*) FROM collections").fetchone() == (7,)
assert len([p for p in out.rglob("*") if p.is_file()]) == 5
assert url in watch("history", profile="art") and url not in watch(
    "history", profile="mixed"
)
issue["stories"][0][0] = "Cybersécurité"
draft.write_text(json.dumps(issue))
watch("render", draft, profile="art", fail=True)
watch("doctor", profile="missing", fail=True)
# Previous filesystem-based publication records stay readable without moving them.
legacy = out / "old-render"
legacy.mkdir()
(legacy / "published.json").write_text(
    json.dumps({"urls": ["https://example.org/legacy"]})
)
assert "https://example.org/legacy" in watch("history", profile="art")
for end, expected in [
    ("2026-03-29T18:00:00+02:00", "2026-03-28T17:00:00+00:00"),
    ("2026-10-25T18:00:00+01:00", "2026-10-24T16:00:00+00:00"),
]:
    assert (
        json.loads(watch("candidates", "--end", end, profile="art"))["start"]
        == expected
    )
print(
    "Profiles, imports, archives, offline weekly reuse, delivery guards and clock changes passed"
)

legacy_root = home / ".local/share/run-watch"
(legacy_root / ".data").mkdir(parents=True)
(legacy_root / ".data/watch.sqlite3").touch()
assert "Output: " + str(legacy_root.resolve()) in watch("doctor")
assert str(out.resolve()) in watch("doctor", profile="art")
print("New, legacy and custom workspaces passed")


draft.write_text(json.dumps({"recipient": "new@example.org"}))
updated = profiles("settings", "art", "--draft", draft, "--save")
assert updated["settings"]["delivery"] == "manual"
draft.write_text(json.dumps({"recipient": "one@example.org, two@example.org"}))
profiles("settings", "art", "--draft", draft, fail=True)
print("Delivery modes and identity checks passed")
