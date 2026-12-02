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
            has_media=bool(p.get("image") or p.get("images") or p.get("media")),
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


PROFILE_API = "https://api.scrapecreators.com/v1/linkedin/profile"
POST_API = "https://api.scrapecreators.com/v1/linkedin/post"


def parse_profile(payload: dict) -> list[Item]:
    """The profile's own posts. Shares and reposts of other people's posts are left out."""
    name = payload.get("name") or ""
    items = []
    seen = set()
    for entry in (payload.get("recentPosts") or []) + (payload.get("activity") or []):
        url = entry.get("link") or ""
        if not str(entry.get("activityType", "")).startswith("Posted by") or url in seen:
            continue
        seen.add(url)
        items.append(
            Item(
                source="linkedin",
                title=entry.get("title") or "",
                url=url,
                date=None,
                author=name,
                text=entry.get("title") or "",
                has_media=bool(entry.get("image")),
            )
        )
    return items


def parse_post(payload: dict, item: Item) -> Item:
    """Fill a profile item with the post's full text, date, and engagement."""
    item.text = payload.get("description") or item.text
    item.title = item.text
    item.date = dates.parse(payload.get("datePublished")) or item.date
    item.points = payload.get("likeCount") or 0
    item.comments = payload.get("commentCount") or 0
    return item


async def fetch_profile(ctx: Context, profile_url: str, full_posts: int) -> list[Item]:
    key = env("SCRAPECREATORS_API_KEY")
    items = parse_profile(await ctx.net.get_json(PROFILE_API, headers={"x-api-key": key}, params={"url": profile_url}))
    # Each full post costs a credit, so only the first few are read in full.
    for item in items[:full_posts]:
        parse_post(await ctx.net.get_json(POST_API, headers={"x-api-key": key}, params={"url": item.url}), item)
    return items
