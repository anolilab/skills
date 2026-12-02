import asyncio
import datetime as dt

import pytest

from social_research.net import Net
from social_research.sources import Context, Failed, youtube

VTT = """WEBVTT
Kind: captions
Language: en

00:00:00.000 --> 00:00:03.388
I'm sure you've heard <c>the term</c> vibe coding.

00:00:03.388 --> 00:00:10.328
I'm sure you've heard <c>the term</c> vibe coding.
Ever since it was coined.
"""


def test_vtt_to_text_drops_timing_tags_and_repeats() -> None:
    assert youtube.vtt_to_text(VTT) == "I'm sure you've heard the term vibe coding. Ever since it was coined."


def test_caption_url_prefers_manual_subtitles_in_the_language() -> None:
    entry = {
        "subtitles": {"de": [{"ext": "vtt", "url": "manual-de"}]},
        "automatic_captions": {"de": [{"ext": "json3", "url": "j"}, {"ext": "vtt", "url": "auto-de"}]},
    }
    assert youtube.caption_url(entry, "de") == "manual-de"
    assert youtube.caption_url({"automatic_captions": entry["automatic_captions"]}, "de-AT") == "auto-de"
    assert youtube.caption_url({}, "en") is None


class FakeNet(Net):
    def __init__(self) -> None:
        pass

    async def get_text(self, url: str, params: dict | None = None, cache: bool = True) -> str:
        return VTT


def test_fetch_attaches_transcripts_to_the_most_watched(monkeypatch: pytest.MonkeyPatch) -> None:
    entries = [
        {
            "title": "small",
            "webpage_url": "u1",
            "upload_date": "20261125",
            "view_count": 100,
            "automatic_captions": {"en": [{"ext": "vtt", "url": "c1"}]},
        },
        {
            "title": "big",
            "webpage_url": "u2",
            "upload_date": "20261125",
            "view_count": 1_000_000,
            "automatic_captions": {"en": [{"ext": "vtt", "url": "c2"}]},
        },
    ]
    monkeypatch.setattr(youtube, "search", lambda query, count, since: entries)
    ctx = Context(net=FakeNet(), since=dt.date(2026, 11, 18), limit=5, transcripts=1)
    small, big = asyncio.run(youtube.fetch(ctx, "vibe coding"))
    assert big.text.startswith("transcript: I'm sure")
    assert not small.text.startswith("transcript:")


def test_a_failed_search_page_is_a_failure_not_an_empty_result(monkeypatch: pytest.MonkeyPatch) -> None:
    class BrokenYoutubeDL:
        def __init__(self, options: dict) -> None:
            pass

        def __enter__(self) -> "BrokenYoutubeDL":
            return self

        def __exit__(self, *exc: object) -> None:
            pass

        def extract_info(self, url: str, download: bool) -> None:
            return None

    monkeypatch.setattr(youtube.yt_dlp, "YoutubeDL", BrokenYoutubeDL)
    with pytest.raises(Failed):
        youtube.search("vibe coding", 3, "20261118")


def test_fetch_skips_videos_older_than_the_window_before_picking_transcripts(monkeypatch: pytest.MonkeyPatch) -> None:
    entries = [
        {
            "title": "old hit",
            "webpage_url": "u1",
            "upload_date": "20250101",
            "view_count": 9_000_000,
            "automatic_captions": {"en": [{"ext": "vtt", "url": "c1"}]},
        },
        {
            "title": "recent",
            "webpage_url": "u2",
            "upload_date": "20261125",
            "view_count": 1_000,
            "automatic_captions": {"en": [{"ext": "vtt", "url": "c2"}]},
        },
    ]
    monkeypatch.setattr(youtube, "search", lambda query, count, since: entries)
    ctx = Context(net=FakeNet(), since=dt.date(2026, 11, 18), limit=5, transcripts=1)
    [recent] = asyncio.run(youtube.fetch(ctx, "vibe coding"))
    assert recent.title == "recent"
    assert recent.text.startswith("transcript:")
