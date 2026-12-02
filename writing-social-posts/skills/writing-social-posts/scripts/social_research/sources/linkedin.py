from __future__ import annotations

import httpx

from .. import dates
from ..models import Item
from . import Context, Skip, env

API = "https://api.scrapecreators.com/v1/linkedin/search/posts"
BUCKETS = ((1, "last-day"), (7, "last-week"), (31, "last-month"), (366, "last-year"))


def bucket(days: int) -> str:
    return next((name for limit, name in BUCKETS if days <= limit), "last-year")


def parse(payload: dict) -> list[Item]:
    return [
        Item(
            source="linkedin",
            title=p.get("description") or "",
            url=p.get("url") or "",
            date=dates.parse(p.get("datePublished")),
            points=p.get("likeCount") or 0,
            comments=p.get("commentCount") or 0,
            author=(p.get("author") or {}).get("name", ""),
            text=p.get("description") or "",
        )
        for p in payload.get("posts", [])
    ]


async def fetch(ctx: Context, query: str) -> list[Item]:
    key = env("SCRAPECREATORS_API_KEY")
    if not query:
        raise Skip("needs a topic")
    if ctx.days > 366:
        raise Skip("LinkedIn search reaches back one year at most; use --days 366 or less")
    try:
        payload = await ctx.net.get_json(
            API, headers={"x-api-key": key}, params={"query": query, "date_posted": bucket(ctx.days)}
        )
    except httpx.HTTPStatusError as error:
        # The API answers a search with no matches with 404 "No posts found".
        if error.response.status_code == 404:
            return []
        raise
    return [i for i in parse(payload) if i.date is None or i.date >= ctx.since]
