from __future__ import annotations

import asyncio
import re
import urllib.parse

import yt_dlp

from .. import dates
from ..models import Item
from . import Context, Failed, Skip


def parse(entry: dict) -> Item:
    return Item(
        source="youtube",
        title=entry.get("title") or "",
        url=entry.get("webpage_url") or entry.get("url") or "",
        date=dates.parse(entry.get("upload_date")),
        # Views dwarf every other source's numbers; a hundred views count as one point.
        points=(entry.get("view_count") or 0) // 100,
        comments=entry.get("comment_count") or 0,
        views=entry.get("view_count") or 0,
        author=entry.get("channel") or entry.get("uploader") or "",
        text=entry.get("description") or "",
    )


def vtt_to_text(vtt: str) -> str:
    lines, previous = [], ""
    for raw in vtt.splitlines():
        line = re.sub(r"<[^>]+>", "", raw).strip()
        if not line or "-->" in line or line.startswith(("WEBVTT", "Kind:", "Language:")) or line.isdigit():
            continue
        if line != previous:
            lines.append(line)
        previous = line
    return " ".join(lines)


class _Silent:
    def debug(self, message: str) -> None:
        pass

    info = warning = error = debug


def search(query: str, count: int, since: str) -> list[dict]:
    # sp=CAI%3D sorts YouTube's results by upload date.
    url = "https://www.youtube.com/results?" + urllib.parse.urlencode({"search_query": query, "sp": "CAI="})
    options = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "ignoreerrors": True,
        "playlistend": count,
        "daterange": yt_dlp.utils.DateRange(since),
        "logger": _Silent(),
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=False)
    # ignoreerrors skips videos that fail to load, but a failed search page also comes back as None.
    if info is None:
        raise Failed("the YouTube search page could not be loaded")
    return [e for e in info.get("entries") or [] if e]


def caption_url(entry: dict, lang: str) -> str | None:
    for pool in (entry.get("subtitles") or {}, entry.get("automatic_captions") or {}):
        for code in (lang, lang.split("-", maxsplit=1)[0], "en"):
            for track in pool.get(code, []):
                if track.get("ext") == "vtt":
                    return track.get("url")
    return None


async def fetch(ctx: Context, query: str) -> list[Item]:
    if not query:
        raise Skip("needs a topic")
    entries = await asyncio.to_thread(search, query, ctx.limit, ctx.since.strftime("%Y%m%d"))
    pairs = [(parse(e), e) for e in entries]
    recent = [(item, entry) for item, entry in pairs if item.date is None or item.date >= ctx.since]
    for item, entry in sorted(recent, key=lambda pair: pair[0].engagement, reverse=True)[: ctx.transcripts]:
        url = caption_url(entry, ctx.lang)
        if url:
            item.text = f"transcript: {vtt_to_text(await ctx.net.get_text(url))}"
    return [item for item, _ in recent]
