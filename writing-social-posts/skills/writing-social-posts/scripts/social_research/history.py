"""Remember each run so the next one can say which stories are new or rising."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

from . import rank
from .models import Story
from .net import cache_dir

MIN_AGE = dt.timedelta(hours=6)
KEEP = 30


def directory(command: str, query: str, sources: list[str]) -> Path:
    key = hashlib.sha256(json.dumps([command, query.lower(), sorted(sources)]).encode()).hexdigest()[:16]
    return cache_dir() / "history" / key


def snapshot(stories: list[Story]) -> list[dict]:
    return [
        {
            "title": s.lead.title,
            "urls": sorted({rank.canonical(i.url) for i in s.items if i.url}),
            "momentum": round(s.momentum, 1),
        }
        for s in stories
    ]


def previous(folder: Path, now: dt.datetime) -> tuple[str, list[dict]] | None:
    """The newest snapshot at least six hours old, so two runs in a row do not compare with each other."""
    for path in sorted(folder.glob("*.json"), reverse=True):
        taken = dt.datetime.strptime(path.stem, "%Y%m%dT%H%M%S").replace(tzinfo=dt.UTC)
        if now - taken >= MIN_AGE:
            try:
                return taken.date().isoformat(), json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                return None
    return None


def compare(stories: list[Story], before: list[dict], since: str) -> None:
    """Label each story new, rising, or steady against the earlier snapshot."""
    for story in stories:
        urls = {rank.canonical(i.url) for i in story.items if i.url}
        words = rank.tokens(story.lead.title)
        match = next(
            (old for old in before if urls & set(old["urls"]) or rank.similar(words, rank.tokens(old["title"]))),
            None,
        )
        if match is None:
            story.trend = f"new since {since}"
        elif story.momentum >= match["momentum"] * 1.25 + 5:
            story.trend = f"rising since {since} ({match['momentum']:.0f} to {story.momentum:.0f})"


def record(folder: Path, stories: list[Story], now: dt.datetime) -> None:
    try:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{now:%Y%m%dT%H%M%S}.json").write_text(json.dumps(snapshot(stories)), encoding="utf-8")
        for old in sorted(folder.glob("*.json"))[:-KEEP]:
            old.unlink()
    except OSError:
        pass
