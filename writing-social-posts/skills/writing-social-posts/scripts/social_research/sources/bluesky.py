from __future__ import annotations

from .. import dates
from ..models import Item
from . import Context, Skip, env

SESSION = "https://bsky.social/xrpc/com.atproto.server.createSession"
SEARCH = "https://api.bsky.app/xrpc/app.bsky.feed.searchPosts"


def parse(payload: dict) -> list[Item]:
    items = []
    for p in payload.get("posts", []):
        author = p.get("author", {}).get("handle", "")
        record = p.get("record", {})
        items.append(
            Item(
                source="bluesky",
                title=record.get("text", ""),
                url=f"https://bsky.app/profile/{author}/post/{p.get('uri', '').rsplit('/', 1)[-1]}",
                date=dates.parse(record.get("createdAt")),
                points=p.get("likeCount", 0) + 2 * p.get("repostCount", 0),
                comments=p.get("replyCount", 0),
                author=f"@{author}",
                text=record.get("text", ""),
            )
        )
    return items


async def fetch(ctx: Context, query: str) -> list[Item]:
    handle, password = env("BSKY_HANDLE"), env("BSKY_APP_PASSWORD")
    if not query:
        raise Skip("needs a topic")
    session = (await ctx.net.post(SESSION, {"identifier": handle, "password": password})).json()
    params = {
        "q": query,
        "sort": "top",
        "limit": min(ctx.limit * 3, 100),
        "since": f"{ctx.since.isoformat()}T00:00:00Z",
    }
    payload = await ctx.net.get_json(
        SEARCH, params=params, cache=False, headers={"Authorization": f"Bearer {session['accessJwt']}"}
    )
    return parse(payload)
