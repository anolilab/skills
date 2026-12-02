from __future__ import annotations

import os

from .. import dates
from ..models import Item
from ..net import Blocked
from . import Context

SCRAPECREATORS = "https://api.scrapecreators.com/v1/reddit/search"


def window(days: int) -> str:
    return "day" if days <= 1 else "week" if days <= 7 else "month" if days <= 31 else "year"


def parse_listing(payload: dict) -> list[Item]:
    items = []
    for child in payload.get("data", {}).get("children", []):
        d = child.get("data", {})
        items.append(
            Item(
                source="reddit",
                title=d.get("title") or "",
                url="https://www.reddit.com" + d.get("permalink", ""),
                date=dates.parse(d.get("created_utc")),
                points=d.get("score") or 0,
                comments=d.get("num_comments") or 0,
                author="r/" + str(d.get("subreddit", "")),
                text=d.get("selftext") or d.get("url_overridden_by_dest") or "",
            )
        )
    return items


def parse_scrapecreators(payload: dict) -> list[Item]:
    return [
        Item(
            source="reddit",
            title=p.get("title") or "",
            url=p.get("url") or "",
            date=dates.parse(p.get("created_utc")),
            points=p.get("score") or 0,
            comments=p.get("num_comments") or 0,
            author="r/" + str(p.get("subreddit", "")),
        )
        for p in payload.get("posts", [])
    ]


async def fetch(ctx: Context, query: str) -> list[Item]:
    t = window(ctx.days)
    try:
        if query:
            subs = "+".join(ctx.subreddits)
            url = f"https://www.reddit.com/r/{subs}/search.json" if subs else "https://www.reddit.com/search.json"
            params = {"q": query, "sort": "top", "t": t, "limit": min(ctx.limit * 3, 100)}
            if subs:
                params["restrict_sr"] = "1"
            items = parse_listing(await ctx.net.get_json(url, params=params))
        else:
            items = []
            for sub in ctx.subreddits or ["all"]:
                url = f"https://www.reddit.com/r/{sub}/top.json"
                items += parse_listing(await ctx.net.get_json(url, params={"t": t, "limit": ctx.limit}))
    except Blocked:
        key = os.environ.get("SCRAPECREATORS_API_KEY", "").strip()
        if not key or not query:
            raise
        payload = await ctx.net.get_json(
            SCRAPECREATORS, headers={"x-api-key": key}, params={"query": query, "sort": "top", "timeframe": t}
        )
        items = parse_scrapecreators(payload)
    return [i for i in items if i.date is None or i.date >= ctx.since]
