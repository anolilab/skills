from __future__ import annotations

import feedparser

from .. import dates
from ..models import Item
from . import Context, Skip

FEED = "https://news.google.com/rss"


def region(lang: str) -> tuple[str, str]:
    if "-" in lang:
        hl, gl = lang.split("-", 1)
        return hl, gl.upper()
    return lang, {"de": "DE", "fr": "FR", "es": "ES", "it": "IT", "nl": "NL"}.get(lang, "US")


def parse(feed_text: str, limit: int) -> list[Item]:
    feed = feedparser.parse(feed_text)
    items = []
    for position, entry in enumerate(feed.entries[:limit]):
        source = entry.get("source", {})
        publisher = source.get("title", "") if isinstance(source, dict) else ""
        title = entry.get("title", "")
        if publisher and title.endswith(f" - {publisher}"):
            title = title[: -len(publisher) - 3]
        item = Item(
            source="news",
            title=title,
            url=entry.get("link", ""),
            date=dates.parse(entry.get("published")),
            author=publisher,
        )
        # The feed has no engagement; its order is the search engine's relevance.
        item.points = max(1, 30 - 2 * position)
        items.append(item)
    return items


async def fetch(ctx: Context, query: str) -> list[Item]:
    if not query:
        raise Skip("needs a topic or --field; the general front page is not about the buyer")
    hl, gl = region(ctx.lang)
    params = {"hl": hl, "gl": gl, "ceid": f"{gl}:{hl}", "q": f"{query} when:{ctx.days}d"}
    items = parse(await ctx.net.get_text(f"{FEED}/search", params=params), ctx.limit)
    return [i for i in items if i.date is None or i.date >= ctx.since]
