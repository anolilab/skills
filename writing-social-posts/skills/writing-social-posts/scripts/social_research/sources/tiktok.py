from __future__ import annotations

from .. import dates
from ..models import Item
from . import Context, Skip, env

API = "https://api.scrapecreators.com/v1/tiktok/search/keyword"
WINDOWS = ((1, "yesterday"), (7, "this-week"), (31, "this-month"), (92, "last-3-months"), (183, "last-6-months"))


def window(days: int) -> str:
    return next((name for limit, name in WINDOWS if days <= limit), "all-time")


def parse(payload: dict) -> list[Item]:
    items = []
    for video in payload.get("search_item_list", []):
        stats = video.get("statistics") or {}
        handle = (video.get("author") or {}).get("unique_id", "")
        items.append(
            Item(
                source="tiktok",
                title=video.get("desc") or "",
                url=video.get("url") or f"https://www.tiktok.com/@{handle}/video/{video.get('aweme_id')}",
                date=dates.parse(video.get("create_time")),
                # Plays dwarf likes; a hundred plays count as one point, like YouTube views.
                points=(stats.get("play_count") or 0) // 100 + (stats.get("share_count") or 0),
                comments=stats.get("comment_count") or 0,
                views=stats.get("play_count") or 0,
                author=f"@{handle}" if handle else "",
                text=video.get("desc") or "",
            )
        )
    return items


async def fetch(ctx: Context, query: str) -> list[Item]:
    key = env("SCRAPECREATORS_API_KEY")
    if not query:
        raise Skip("needs a topic")
    payload = await ctx.net.get_json(
        API, headers={"x-api-key": key}, params={"query": query, "date_posted": window(ctx.days), "trim": "true"}
    )
    return [i for i in parse(payload) if i.date is None or i.date >= ctx.since]
