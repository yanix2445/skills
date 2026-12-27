"""Rank editorial assessments, then fit the most useful format into the issue."""

from pathlib import Path

from settings import RULES

LIMITS = RULES["limits"]


def reading_seconds(row, new_topic):
    theme, title, body, bullets, _, source, _, _ = row
    copy = " ".join([theme if new_topic else "", source, title, body, *bullets])
    return (len(copy.split()) + 2) // 3 + 4 + 2 * new_topic


def duration(stories):
    topics = set()
    seconds = 0
    for row in stories:
        seconds += reading_seconds(row, row[0] not in topics)
        topics.add(row[0])
    return seconds


def select(stories, ratings, weekly=False):
    if len(ratings) != len(stories):
        raise ValueError("Provide one rating per story")
    ranked = []
    for row, rating in zip(stories, ratings):
        points = rating["points"]
        if len(points) != len(LIMITS) or any(
            type(n) is not int or not 0 <= n <= cap for n, cap in zip(points, LIMITS)
        ):
            raise ValueError("Invalid editorial score")
        if not rating.get("reason", "").strip():
            raise ValueError("Explain each score")
        ranked.append((bool(rating.get("urgent")), sum(points), row, rating))

    target, budget = RULES["weekly" if weekly else "daily"]
    elapsed = 0
    selected, topics, seen = [], set(), set()
    log = [
        "# Sélection éditoriale",
        "",
        " · ".join(
            f"{name} /{cap}"
            for name, cap in zip(
                [
                    "Pertinence",
                    "Impact",
                    "Découverte",
                    "Utilité",
                    "Apprentissage",
                    "Sources",
                    "Portée future",
                ],
                LIMITS,
            )
        ),
        "",
        "| Sujet | Points | Total | Format | Motif |",
        "|---|---|---:|---|---|",
    ]
    for urgent, score, row, rating in sorted(ranked, key=lambda x: x[:2], reverse=True):
        theme, title, desc, bullets, image, source, label, url = row
        tier = "hors sélection"
        if url in seen:
            tier = "doublon"
        elif urgent or score >= RULES["brief"]:
            seen.add(url)
            tier = "réserve"
            options = []
            if (urgent or score >= RULES["full"]) and bullets and image:
                options.append(("détaillé", desc, bullets, label))
            if urgent or score >= RULES["short"]:
                summary = rating.get("short", "").strip() or desc.strip()
                if not summary:
                    raise ValueError("A summary is required for important notices")
                options.append(("court", summary, [], ""))
            if not urgent:
                options.append(("brève", "", [], ""))
                if elapsed >= target and len(options) > 1:
                    options.pop(0)
            for mode, body, items, link in options:
                candidate = [theme, title, body, items, image, source, link, url]
                cost = reading_seconds(candidate, theme not in topics)
                if elapsed + cost > budget and not (urgent and mode == "court"):
                    continue
                tier = mode
                elapsed += cost
                topics.add(theme)
                selected.append(candidate)
                break
        note = rating["reason"].replace("|", "/")
        log.append(
            f"| [{title}]({url}) | {' + '.join(map(str, rating['points']))} | {score} | {tier} | {note} |"
        )
    log[2:2] = [
        f"Lecture estimée · {elapsed // 60} min {elapsed % 60:02d} s · {len(selected)} sujets",
        "",
    ]
    Path("scores.md").write_text("\n".join(log) + "\n")
    return selected
