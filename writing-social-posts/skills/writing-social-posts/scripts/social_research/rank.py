"""Score items within their source, then group the same story across sources."""

from __future__ import annotations

import datetime as dt
import math
import re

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

    The query's own words are left out, because every result shares them.
    """
    ignored = tokens(query)
    stories: list[tuple[set[str], Story]] = []
    for item in sorted(items, key=lambda i: i.score, reverse=True):
        words = tokens(item.title) - ignored
        for story_words, story in stories:
            if similar(words, story_words):
                story.items.append(item)
                story_words.update(words)
                break
        else:
            stories.append((words, Story(items=[item])))
    return sorted((story for _, story in stories), key=lambda s: s.momentum, reverse=True)


def dedupe(items: list[Item]) -> list[Item]:
    seen: set[str] = set()
    unique = []
    for item in items:
        key = item.url.split("?")[0].rstrip("/") or item.title
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique
