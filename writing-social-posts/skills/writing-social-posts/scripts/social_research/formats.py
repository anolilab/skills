"""Name the shape of a post's opening, so spreading formats can be counted."""

from __future__ import annotations

import re
import statistics
from dataclasses import dataclass, field

from .models import Item

# Ordered: the first shape that matches wins.
SHAPES: tuple[tuple[str, str, re.Pattern[str]], ...] = tuple(
    (name, label, re.compile(pattern, re.IGNORECASE))
    for name, label, pattern in (
        ("is-dead", '"X is dead"', r"\b(?:is|are) dead\b|\bist tot\b|\bsind tot\b"),
        ("year-compare", "a comparison across years", r"\b(?:19|20)\d\d\b.*\b(?:19|20)\d\d\b"),
        ("hot-take", "an announced hot take", r"unpopular opinion|hot take|controversial|unbeliebte meinung"),
        ("i-was-wrong", '"I was wrong"', r"\bi was wrong\b|\bich lag falsch\b|\bi changed my mind\b"),
        ("stop-doing", '"Stop doing X"', r"^(?:stop|quit|hör(?:t)? auf)\b"),
        ("versus", "X vs. Y", r"\bvs\.?\b|\bversus\b"),
        (
            "number-list",
            "a numbered list",
            r"^\d+\s+\w+|\b\d+ (?:things|ways|lessons|mistakes|tools|tips|dinge|fehler|tipps)\b",
        ),
        (
            "story",
            "a story opening",
            r"^(?:last (?:week|month|year)|yesterday|\d+ (?:years?|months?) ago"
            r"|letzte woche|gestern|vor \d+ (?:jahren|monaten))",
        ),
        ("how-i", '"How I/we did X"', r"^(?:how (?:i|we)\b|so habe ich|wie (?:ich|wir))"),
        (
            "nobody-talks",
            '"Nobody talks about X"',
            r"nobody (?:talks|is talking)|no one (?:talks|is talking)|redet niemand",
        ),
        ("question", "a question", r"\?\s*$"),
    )
)


def hook(item: Item) -> str:
    text = (item.text or item.title).strip()
    return text.split("\n", 1)[0].strip()[:200]


def shape(item: Item) -> tuple[str, str]:
    opening = hook(item)
    for name, label, pattern in SHAPES:
        if pattern.search(opening):
            return name, label
    if item.has_media and len(opening) <= 80:
        return "image-one-liner", "an image with one line"
    return "other", "no common shape"


@dataclass
class Format:
    name: str
    label: str
    items: list[Item] = field(default_factory=list)

    @property
    def median_engagement(self) -> float:
        return statistics.median(i.engagement for i in self.items) if self.items else 0.0


def tally(items: list[Item]) -> list[Format]:
    """Group posts by opening shape, most engaging shapes first; 'other' always last."""
    groups: dict[str, Format] = {}
    for item in items:
        name, label = shape(item)
        groups.setdefault(name, Format(name, label)).items.append(item)
    for group in groups.values():
        group.items.sort(key=lambda i: i.engagement, reverse=True)
    return sorted(groups.values(), key=lambda g: (g.name == "other", -g.median_engagement, -len(g.items)))
