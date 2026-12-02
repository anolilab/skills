from __future__ import annotations

import datetime as dt

from .. import dates
from ..models import Item
from . import Context

API = "https://hn.algolia.com/api/v1/search"


def parse(payload: dict) -> list[Item]:
    items = []
    for hit in payload.get("hits", []):
        discussion = f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
        items.append(
            Item(
                source="hn",
                title=hit.get("title") or "",
                url=hit.get("url") or discussion,
                date=dates.parse(hit.get("created_at_i")),
                points=hit.get("points") or 0,
                comments=hit.get("num_comments") or 0,
                author=hit.get("author") or "",
                text=f"discussion: {discussion}",
            )
        )
    return items


async def fetch(ctx: Context, query: str) -> list[Item]:
    since = int(dt.datetime.combine(ctx.since, dt.time(), dt.UTC).timestamp())
    if query:
        params = {
            "query": query,
            "tags": "story",
            "hitsPerPage": ctx.limit * 3,
            "numericFilters": f"created_at_i>{since}",
        }
    else:
        params = {"tags": "front_page", "hitsPerPage": ctx.limit, "numericFilters": f"created_at_i>{since}"}
    return parse(await ctx.net.get_json(API, params=params))
