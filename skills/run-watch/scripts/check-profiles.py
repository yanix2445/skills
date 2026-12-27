"""Offline profile, import, collection and email integration tests."""

import json, os, subprocess, sys, tempfile
from pathlib import Path
from email.parser import BytesParser
from email.policy import default
from catalogue import load

home = Path(tempfile.mkdtemp())
scripts = Path(__file__).resolve().parent
env = dict(os.environ, HOME=str(home), PATH=str(home) + os.pathsep + os.environ["PATH"])
for key in ("RUN_WATCH_CONFIG", "RUN_WATCH_PROFILE"):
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
for weekly in (False, True):
    draft.write_text(json.dumps(dict(issue, weekly=weekly)))
    folder = Path(watch("render", draft, profile="art").splitlines()[0][5:])
    mail = BytesParser(policy=default).parsebytes((folder / "digest.eml").read_bytes())
    html = mail.get_body(("html",)).get_content()
    archive = folder / "digest.html"
    assert (folder / "digest.md").is_file()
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
watch("record", folder, profile="art")
assert url in watch("history", profile="art") and url not in watch(
    "history", profile="mixed"
)
issue["stories"][0][0] = "Cybersécurité"
draft.write_text(json.dumps(issue))
watch("render", draft, profile="art", fail=True)
watch("doctor", profile="missing", fail=True)
print("Profile, imports, feed filtering, branding and history tests passed")
