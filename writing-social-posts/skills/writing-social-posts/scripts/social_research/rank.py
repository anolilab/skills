"""Score items within their source, then group the same story across sources."""

from __future__ import annotations

import datetime as dt
import math
import re
import urllib.parse

from .models import Item, Story

HALF_LIFE_DAYS = 7
# English and German filler words that say nothing about which story a title is about.
STOPWORDS = frozenset(
    (
        "a an and are as at be by for from has have how in into is it its of on or that the this to was what "
        "when why will with you your "
        "der die das und ist ein eine mit von für auf den dem des im zu"
    ).split()
)


def score(items: list[Item], today: dt.date | None = None) -> None:
    """Engagement relative to the best item of the same source, decayed by age."""
    today = today or dt.date.today()
    best: dict[str, float] = {}
    for item in items:
        best[item.source] = max(best.get(item.source, 0.0), math.log1p(item.engagement))
    for item in items:
        relative = math.log1p(item.engagement) / best[item.source] if best[item.source] else 0.0
        age = (today - item.date).days if item.date else HALF_LIFE_DAYS
        item.score = round(100 * relative * 0.5 ** (max(age, 0) / HALF_LIFE_DAYS), 1)


def stem(word: str) -> str:
    for suffix in ("ing", "es", "s", "ed"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            return word[: -len(suffix)]
    return word


def tokens(text: str) -> set[str]:
    words = re.findall(r"[\w']+", text.lower())
    return {stem(w) for w in words if len(w) > 2 and w not in STOPWORDS}


def similar(a: set[str], b: set[str]) -> bool:
    if not a or not b:
        return False
    overlap = len(a & b)
    return overlap >= 3 and overlap / min(len(a), len(b)) >= 0.34


def group(items: list[Item], query: str = "") -> list[Story]:
    """Greedy clustering on title words; good enough to see one story on several sources.

    Items with the same URL always share a story. The query's own words are left out of
    the title comparison, because every result shares them.
    """
    ignored = tokens(query)
    stories: list[tuple[set[str], Story]] = []
    for item in sorted(items, key=lambda i: i.score, reverse=True):
        words = tokens(item.title) - ignored
        url = canonical(item.url)
        for story_words, story in stories:
            if similar(words, story_words) or (url and any(canonical(i.url) == url for i in story.items)):
                story.items.append(item)
                story_words.update(words)
                break
        else:
            stories.append((words, Story(items=[item])))
    return sorted((story for _, story in stories), key=lambda s: s.momentum, reverse=True)


TRACKING_PARAMS = frozenset({"fbclid", "gclid", "ref", "ref_src", "si", "igsh"})


def canonical(url: str) -> str:
    """The URL without tracking parameters or a trailing slash; identity parameters such as id and v stay."""
    parts = urllib.parse.urlsplit(url)
    query = [
        (k, v)
        for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
        if k not in TRACKING_PARAMS and not k.startswith("utm_")
    ]
    path = parts.path.rstrip("/")
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc.lower(), path, urllib.parse.urlencode(query), ""))


def dedupe(items: list[Item]) -> list[Item]:
    """Drop repeats within a source. The same URL from two sources stays: both are evidence."""
    seen: set[tuple[str, str]] = set()
    unique = []
    for item in items:
        key = (item.source, canonical(item.url) or item.title)
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique
