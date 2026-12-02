from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import os
import shutil

import httpx

from . import formats, history, rank, report
from .models import Item, SourceReport
from .net import Blocked, Net, cache_dir
from .sources import (
    Context,
    Failed,
    Skip,
    bluesky,
    github,
    hn,
    instagram,
    linkedin,
    news,
    reddit,
    threads,
    tiktok,
    x,
    youtube,
)

SOURCES = {
    "hn": hn,
    "reddit": reddit,
    "news": news,
    "youtube": youtube,
    "linkedin": linkedin,
    "x": x,
    "bluesky": bluesky,
    "tiktok": tiktok,
    "instagram": instagram,
    "threads": threads,
    "github": github,
}
ALL_SOURCES = tuple(SOURCES)
# Run unless --sources says otherwise. The rest spend credits or only suit some audiences, so they run on request.
DEFAULT_SOURCES = ("hn", "reddit", "news", "youtube", "linkedin", "x", "bluesky")
KEYS = {
    "linkedin": ["SCRAPECREATORS_API_KEY"],
    "x": ["X_BEARER_TOKEN", "SCRAPECREATORS_API_KEY"],
    "bluesky": ["BSKY_HANDLE", "BSKY_APP_PASSWORD"],
    "tiktok": ["SCRAPECREATORS_API_KEY"],
    "instagram": ["SCRAPECREATORS_API_KEY"],
    "threads": ["SCRAPECREATORS_API_KEY"],
}


async def run_source(name: str, ctx: Context, query: str) -> tuple[SourceReport, list]:
    try:
        items = await asyncio.wait_for(SOURCES[name].fetch(ctx, query), timeout=90)
    except Skip as reason:
        return SourceReport(name, "skipped", str(reason)), []
    except Failed as reason:
        return SourceReport(name, "failed", str(reason)), []
    except Blocked as reason:
        hint = "; set SCRAPECREATORS_API_KEY to search through it instead" if name == "reddit" else ""
        return SourceReport(name, "failed", f"{reason}{hint}"), []
    except httpx.HTTPStatusError as error:
        return SourceReport(name, "failed", f"HTTP {error.response.status_code}"), []
    except (TimeoutError, httpx.HTTPError, ValueError, KeyError) as error:
        return SourceReport(name, "failed", f"{type(error).__name__}: {str(error)[:120]}"), []
    items = sorted(items, key=lambda i: i.engagement, reverse=True)[: ctx.limit]
    return SourceReport(name, "ok", count=len(items)), items


async def research(args: argparse.Namespace, query: str, title: str) -> str:
    since = dt.date.today() - dt.timedelta(days=args.days)
    net = Net(use_cache=not args.no_cache)
    ctx = Context(
        net=net,
        since=since,
        limit=args.limit,
        lang=args.lang,
        subreddits=[s.strip().removeprefix("r/") for s in args.subreddits.split(",") if s.strip()],
        x_handle=getattr(args, "x_handle", "").lstrip("@"),
        transcripts=args.transcripts,
    )
    names = [s.strip() for s in args.sources.split(",") if s.strip()] or list(DEFAULT_SOURCES)
    if unknown := [n for n in names if n not in SOURCES]:
        raise SystemExit(f"unknown source(s): {', '.join(unknown)}; choose from {', '.join(ALL_SOURCES)}")
    own: list[Item] = []
    try:
        results = await asyncio.gather(*(run_source(name, ctx, query) for name in names))
        if getattr(args, "linkedin_url", ""):
            profile_report, own = await run_profile(ctx, args.linkedin_url, args.full_posts)
            results.append((profile_report, []))
    finally:
        await net.close()
    reports = [r for r, _ in results if r.status != "skipped" or args.sources or r.name not in KEYS]
    items = rank.dedupe([item for _, found in results for item in found])
    if args.command == "formats":
        return report.formats_markdown(title, since.isoformat(), reports, formats.tally(items), args.top)
    if getattr(args, "person", ""):
        needle = args.person.lower()
        items = [
            i for i in items if needle in f"{i.title} {i.text} {i.author}".lower() or (i.source == "x" and ctx.x_handle)
        ]
    items = rank.dedupe(items + own)
    rank.score(items)
    stories = rank.group(items, query)
    if not args.no_history:
        now = dt.datetime.now(dt.UTC)
        folder = history.directory(args.command, query, names)
        if earlier := history.previous(folder, now):
            history.compare(stories, earlier[1], earlier[0])
        history.record(folder, stories, now)
    if args.json:
        return report.as_json(title, since.isoformat(), reports, stories)
    return report.markdown(title, since.isoformat(), reports, stories, args.top)


async def run_profile(ctx: Context, url: str, full_posts: int) -> tuple[SourceReport, list]:
    try:
        items = await asyncio.wait_for(linkedin.fetch_profile(ctx, url, full_posts), timeout=90)
    except Skip as reason:
        return SourceReport("linkedin-profile", "skipped", str(reason)), []
    except httpx.HTTPStatusError as error:
        return SourceReport("linkedin-profile", "failed", f"HTTP {error.response.status_code}"), []
    except (httpx.HTTPError, TimeoutError, ValueError, KeyError) as error:
        return SourceReport("linkedin-profile", "failed", f"{type(error).__name__}: {str(error)[:120]}"), []
    return SourceReport("linkedin-profile", "ok", count=len(items)), items


def doctor() -> str:
    lines = ["Sources:"]
    for name in ALL_SOURCES:
        keys = KEYS.get(name)
        if not keys:
            note = "ready, no key needed"
            if name == "reddit":
                note += " (some networks are blocked; SCRAPECREATORS_API_KEY is the fallback)"
            if name == "youtube":
                note += " (yt-dlp comes with the script)"
        elif name == "x":
            set_keys = [k for k in keys if os.environ.get(k)]
            note = f"ready via {set_keys[0]}" if set_keys else "needs X_BEARER_TOKEN or SCRAPECREATORS_API_KEY"
        else:
            missing = [k for k in keys if not os.environ.get(k)]
            note = "ready" if not missing else "needs " + " and ".join(missing)
        if name == "github":
            note += " (GITHUB_TOKEN raises the rate limit)"
        if name not in DEFAULT_SOURCES:
            note += "; runs only when --sources names it"
        lines.append(f"  {name}: {note}")
    lines.append(f"Cache: {cache_dir()} (six hours; --no-cache skips it)")
    lines.append(f"uv: {'found' if shutil.which('uv') else 'not on PATH'}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="research.py", description="What people discussed recently, as ranked stories."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def common(p: argparse.ArgumentParser, days: int) -> None:
        p.add_argument("--days", type=int, default=days, help=f"look-back window in days (default {days})")
        p.add_argument("--limit", type=int, default=10, help="items kept per source (default 10)")
        p.add_argument("--top", type=int, default=15, help="stories printed (default 15)")
        p.add_argument("--sources", default="", help="comma-separated: " + ",".join(ALL_SOURCES))
        p.add_argument("--subreddits", default="", help="comma-separated subreddits to search or list")
        p.add_argument("--lang", default="en", help="news and caption language, such as en, de, or en-GB")
        p.add_argument("--transcripts", type=int, default=0, help="fetch captions for the top N videos")
        p.add_argument("--no-cache", action="store_true", help="skip the six-hour response cache")
        p.add_argument("--no-history", action="store_true", help="neither compare with nor record this run")
        p.add_argument("--json", action="store_true", help="print JSON")

    search = sub.add_parser("search", help="a topic")
    search.add_argument("topic")
    common(search, 30)

    discover = sub.add_parser("discover", help="what is rising, optionally within a field")
    discover.add_argument("--field", default="", help="the buyer's field; omit for general front pages")
    common(discover, 7)

    person = sub.add_parser("person", help="what a person did and said recently")
    person.add_argument("name")
    person.add_argument("--x-handle", default="", help="their X handle, to include their own posts")
    person.add_argument("--linkedin-url", default="", help="their LinkedIn profile URL, to include their own posts")
    person.add_argument("--full-posts", type=int, default=3, help="own LinkedIn posts read in full (one credit each)")
    common(person, 30)

    shapes = sub.add_parser("formats", help="which post shapes spread in a field (LinkedIn and X)")
    shapes.add_argument("--field", required=True, help="the buyer's field, as a search phrase")
    common(shapes, 30)
    shapes.set_defaults(sources="linkedin,x", limit=40)

    sub.add_parser("doctor", help="which sources are ready")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "doctor":
        print(doctor())
        return 0
    if args.command == "search":
        output = asyncio.run(research(args, args.topic, args.topic))
    elif args.command == "discover":
        output = asyncio.run(research(args, args.field, f"discover {args.field}".strip()))
    elif args.command == "formats":
        output = asyncio.run(research(args, args.field, f"formats in {args.field}"))
    else:
        args.person = args.name
        output = asyncio.run(research(args, f'"{args.name}"', args.name))
    print(output)
    return 0
