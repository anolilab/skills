from __future__ import annotations

import datetime as dt
import os

from .. import dates
from ..models import Item
from . import Context, Skip

X_API = "https://api.x.com/2/tweets/search/recent"
SCRAPECREATORS = "https://api.scrapecreators.com/v1/twitter/search/posts"


def parse_x_api(payload: dict) -> list[Item]:
    users = {u["id"]: u.get("username", "") for u in payload.get("includes", {}).get("users", [])}
    items = []
    for t in payload.get("data", []):
        m = t.get("public_metrics", {})
        user = users.get(t.get("author_id"), "")
        items.append(
            Item(
                source="x",
                title=t.get("text", ""),
                url=f"https://x.com/{user or 'i'}/status/{t['id']}",
                date=dates.parse(t.get("created_at")),
                points=m.get("like_count", 0) + 2 * m.get("retweet_count", 0) + m.get("quote_count", 0),
                comments=m.get("reply_count", 0),
                author=f"@{user}" if user else "",
                text=t.get("text", ""),
            )
        )
    return items


def parse_scrapecreators(payload: dict) -> list[Item]:
    items = []
    for p in payload.get("posts", []):
        legacy = p.get("legacy") or {}
        url = p.get("url") or ""
        handle = url.split("/")[3] if url.count("/") >= 4 else ""
        items.append(
            Item(
                source="x",
                title=legacy.get("full_text", ""),
                url=url,
                date=dates.parse(legacy.get("created_at")),
                points=legacy.get("favorite_count", 0)
                + 2 * legacy.get("retweet_count", 0)
                + legacy.get("quote_count", 0),
                comments=legacy.get("reply_count", 0),
                author=f"@{handle}" if handle else "",
                text=legacy.get("full_text", ""),
            )
        )
    return items


def compose(query: str, handle: str) -> str:
    parts = [f"from:{handle}"] if handle else []
    if query:
        parts.append(query)
    return " ".join(parts)


async def fetch(ctx: Context, query: str) -> list[Item]:
    text = compose(query, ctx.x_handle)
    if not text:
        raise Skip("needs a topic or --x-handle")
    bearer = os.environ.get("X_BEARER_TOKEN", "").strip()
    scrape_key = os.environ.get("SCRAPECREATORS_API_KEY", "").strip()
    if bearer:
        # Recent search covers the last seven days, whatever --days asks for.
        start = max(
            dt.datetime.combine(ctx.since, dt.time(), dt.UTC), dt.datetime.now(dt.UTC) - dt.timedelta(days=6, hours=23)
        )
        params = {
            "query": f"{text} -is:retweet",
            "max_results": min(max(ctx.limit * 3, 10), 100),
            "start_time": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sort_order": "relevancy",
            "tweet.fields": "created_at,public_metrics,author_id",
            "expansions": "author_id",
            "user.fields": "username",
        }
        items = parse_x_api(await ctx.net.get_json(X_API, params=params, headers={"Authorization": f"Bearer {bearer}"}))
    elif scrape_key:
        items = parse_scrapecreators(
            await ctx.net.get_json(SCRAPECREATORS, params={"query": text}, headers={"x-api-key": scrape_key})
        )
    else:
        raise Skip("set X_BEARER_TOKEN or SCRAPECREATORS_API_KEY")
    return [i for i in items if i.date is None or i.date >= ctx.since]
