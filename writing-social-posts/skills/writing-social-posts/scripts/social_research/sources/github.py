from __future__ import annotations

import os

from .. import dates
from ..models import Item
from . import Context, Skip

API = "https://api.github.com/search/repositories"


def parse(payload: dict) -> list[Item]:
    return [
        Item(
            source="github",
            title=f"{repo.get('full_name')}: {repo.get('description') or ''}".strip(": "),
            url=repo.get("html_url") or "",
            date=dates.parse(repo.get("created_at")),
            points=repo.get("stargazers_count") or 0,
            comments=repo.get("forks_count") or 0,
            author=(repo.get("owner") or {}).get("login", ""),
            text=repo.get("description") or "",
        )
        for repo in payload.get("items", [])
    ]


async def fetch(ctx: Context, query: str) -> list[Item]:
    if not query:
        raise Skip("needs a topic")
    headers = {"Accept": "application/vnd.github+json"}
    if token := os.environ.get("GITHUB_TOKEN", "").strip():
        headers["Authorization"] = f"Bearer {token}"
    params = {
        "q": f"{query} created:>={ctx.since.isoformat()}",
        "sort": "stars",
        "order": "desc",
        "per_page": min(ctx.limit * 2, 50),
    }
    return parse(await ctx.net.get_json(API, params=params, headers=headers))
