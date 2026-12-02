from __future__ import annotations

import json
from dataclasses import asdict

from .formats import Format, hook
from .models import Item, SourceReport, Story

VIEW_SOURCES = ("youtube", "tiktok")
NEWS_SOURCES = ("hn", "reddit", "news", "x", "youtube", "bluesky", "tiktok", "instagram", "threads", "github")


def linkedin_gap(story: Story, linkedin_ran: bool) -> bool:
    """A story moving elsewhere that LinkedIn has not picked up: the best news-jacking material."""
    return linkedin_ran and "linkedin" not in story.sources and any(s in NEWS_SOURCES for s in story.sources)


def describe(item: Item) -> str:
    parts = [item.date.isoformat() if item.date else "undated", item.author]
    if item.source in VIEW_SOURCES:
        parts.append(f"{item.views} views")
    elif item.source != "news":
        parts.append(f"{item.points} pts")
    if item.comments:
        parts.append(f"{item.comments} comments")
    return " · ".join(p for p in parts if p)


def markdown(title: str, since: str, reports: list[SourceReport], stories: list[Story], top: int) -> str:
    linkedin_ran = any(r.name == "linkedin" and r.status == "ok" for r in reports)
    lines = [f"# {title}: since {since}", ""]
    lines.append(
        "Sources: "
        + "; ".join(f"{r.name} {r.count}" if r.status == "ok" else f"{r.name} {r.status} ({r.detail})" for r in reports)
    )
    if not linkedin_ran:
        lines.append("LinkedIn was not searched, so stories cannot be checked against it.")
    lines.append("")
    for number, story in enumerate(stories[:top], start=1):
        lead = story.lead
        flag = " · not found on LinkedIn" if linkedin_gap(story, linkedin_ran) else ""
        lines.append(f"{number}. {lead.title}")
        lines.append(f"   [{', '.join(story.sources)}] momentum {story.momentum:.0f}{flag}")
        if story.trend:
            lines.append(f"   {story.trend}")
        lines.append(f"   {lead.source}: {describe(lead)}")
        lines.append(f"   {lead.url}")
        if lead.text and lead.source != "news":
            lines.append(f"   {lead.text[:240]}")
        lines.extend(
            f"   also {other.source}: {other.url} ({describe(other)})" for other in story.items if other is not lead
        )
        lines.append("")
    if len(stories) > top:
        lines.append(f"{len(stories) - top} more stories; raise --top to see them.")
    return "\n".join(lines)


def as_json(title: str, since: str, reports: list[SourceReport], stories: list[Story]) -> str:
    linkedin_ran = any(r.name == "linkedin" and r.status == "ok" for r in reports)
    return json.dumps(
        {
            "query": title,
            "since": since,
            "sources": [asdict(r) for r in reports],
            "stories": [
                {
                    "momentum": round(s.momentum, 1),
                    "sources": s.sources,
                    "not_found_on_linkedin": linkedin_gap(s, linkedin_ran),
                    "trend": s.trend,
                    "items": [i.to_dict() for i in s.items],
                }
                for s in stories
            ],
        },
        ensure_ascii=False,
        indent=2,
    )


def formats_markdown(title: str, since: str, reports: list[SourceReport], groups: list[Format], top: int) -> str:
    lines = [f"# {title}: since {since}", ""]
    lines.append(
        "Sources: "
        + "; ".join(f"{r.name} {r.count}" if r.status == "ok" else f"{r.name} {r.status} ({r.detail})" for r in reports)
    )
    if not any(g.items for g in groups):
        lines.append("")
        lines.append("No posts to read. This mode needs SCRAPECREATORS_API_KEY (LinkedIn and X) or X_BEARER_TOKEN.")
        return "\n".join(lines)
    lines.append("")
    for group in groups[:top]:
        lines.append(f"## {group.label}: {len(group.items)} post(s), median engagement {group.median_engagement:.0f}")
        for item in group.items[:3]:
            lines.append(f"- {hook(item)}")
            lines.append(f"  {item.source}: {describe(item)} · {item.url}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
