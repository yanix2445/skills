"""Offline regression checks. Capture output in memory to preserve the user preview."""

import sys

sys.dont_write_bytecode = True
from email.parser import BytesParser
from email.policy import default
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from render import render, template

assert (
    sha256(template.encode()).hexdigest()
    == "b9d5e9330fa0e57e9537218f003dbc3229610c8e98f77745e4d2ea7bb25f3211"
), "Review changes to the approved newsletter"
url = "https://example.org/news?a=1&b=2"
issue = dict(
    date="27 décembre 2026",
    window_end="2026-12-27T02:00:00Z",
    headline="Un titre <test>",
    preview="Aperçu",
    stories=[
        [
            "IA et nouveaux modèles",
            "Sujet & test",
            "Résumé",
            [],
            "",
            "Revue",
            "",
            "https://example.org/news?a=1&b=2",
        ]
    ],
    ratings=[
        dict(points=[15, 12, 10, 10, 9, 8, 7], reason="Essai", short="Lecture rapide")
    ],
    timestamps={url: dict(date="2026-12-26T23:45:00Z", date_kind="published")},
)


def generate(data, demo=False):
    with (
        patch.object(Path, "write_text"),
        patch.object(Path, "mkdir"),
        patch.object(Path, "write_bytes") as save,
    ):
        render(data, demo)
        return BytesParser(policy=default).parsebytes(save.call_args.args[0])


for weekly, subject in [(False, "Le journal du jour"), (True, "L’hebdo")]:
    mail = generate(dict(issue, weekly=weekly))
    html = mail.get_body(("html",)).get_content()
    assert mail["Subject"] == subject and html.count("<a ") == 1
    assert "27 déc. 2026 à 00:45" in html and "Lecture rapide" in html
    assert "&lt;test&gt;" in html and "oklch(" not in html and "↗" in html
    assert "Sujet & test" in mail.get_body(("plain",)).get_content()

old = dict(issue, window_end="2026-12-29T00:00:00Z")
assert generate(dict(old, weekly=True))["Subject"] == "L’hebdo"
sample = dict(issue, timestamps={url: dict(example=True)})
assert not generate(sample, True)["To"]
for bad in [
    old,
    sample,
    dict(issue, ratings=[]),
    dict(issue, headline=""),
    dict(issue, window_end="2026-12-26T00:00:00Z"),
]:
    try:
        generate(bad)
    except (ValueError, KeyError):
        continue
    raise AssertionError("Invalid input accepted")
print("Daily, weekly, demo, template and invalid input checks passed")
