from __future__ import annotations

from .. import dates
from ..models import Item
from . import Context, Skip, env

API = "https://api.scrapecreators.com/v1/threads/search"


def parse(payload: dict) -> list[Item]:
    items = []
    for post in payload.get("posts", []):
        user = (post.get("user") or {}).get("username", "")
        text = (post.get("caption") or {}).get("text", "")
        items.append(
            Item(
                source="threads",
                title=text,
                url=f"https://www.threads.com/@{user}/post/{post.get('code')}",
                date=dates.parse(post.get("taken_at")),
                points=(post.get("like_count") or 0) + 2 * (post.get("reshare_count") or 0),
                comments=post.get("direct_reply_count") or 0,
                author=f"@{user}" if user else "",
                text=text,
            )
        )
    return items


async def fetch(ctx: Context, query: str) -> list[Item]:
    key = env("SCRAPECREATORS_API_KEY")
    if not query:
        raise Skip("needs a topic")
    # Threads search returns ten posts and takes no date filter, so the window is applied here.
    payload = await ctx.net.get_json(API, headers={"x-api-key": key}, params={"query": query, "trim": "true"})
    return [i for i in parse(payload) if i.date is None or i.date >= ctx.since]
