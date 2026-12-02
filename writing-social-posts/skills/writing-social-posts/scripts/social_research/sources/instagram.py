from __future__ import annotations

from .. import dates
from ..models import Item
from . import Context, Skip, env

API = "https://api.scrapecreators.com/v2/instagram/reels/search"


def window(days: int) -> str:
    return "last-week" if days <= 7 else "last-month" if days <= 31 else "last-year"


def parse(payload: dict) -> list[Item]:
    items = []
    for reel in payload.get("reels", []):
        owner = (reel.get("owner") or {}).get("username", "")
        items.append(
            Item(
                source="instagram",
                title=reel.get("caption") or "",
                url=reel.get("url") or f"https://www.instagram.com/reel/{reel.get('shortcode')}/",
                date=dates.parse(reel.get("taken_at")),
                points=reel.get("like_count") or 0,
                comments=reel.get("comment_count") or 0,
                author=f"@{owner}" if owner else "",
                text=reel.get("caption") or "",
            )
        )
    return items


async def fetch(ctx: Context, query: str) -> list[Item]:
    key = env("SCRAPECREATORS_API_KEY")
    if not query:
        raise Skip("needs a topic")
    payload = await ctx.net.get_json(
        API, headers={"x-api-key": key}, params={"query": query, "date_posted": window(ctx.days)}
    )
    return [i for i in parse(payload) if i.date is None or i.date >= ctx.since]
