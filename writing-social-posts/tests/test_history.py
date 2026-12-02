import datetime as dt
import json
from pathlib import Path

from social_research import history, rank
from social_research.models import Item, Story

TODAY = dt.date(2026, 12, 2)


def story(title: str, url: str, points: int) -> Story:
    item = Item(source="hn", title=title, url=url, date=TODAY, points=points)
    rank.score([item], today=TODAY)
    return Story(items=[item])


def test_new_and_rising_stories_are_labelled() -> None:
    steady = story("Treasury CIO vibe codes a game", "https://a.example/1", 50)
    rising = story("Amazon releases open weights model", "https://b.example/2", 50)
    fresh = story("Brand new topic nobody saw", "https://c.example/3", 50)
    before = [
        {"title": "Treasury CIO vibe codes a game", "urls": ["https://a.example/1"], "momentum": steady.momentum},
        {"title": "Amazon releases open weights model", "urls": ["https://b.example/2"], "momentum": 10},
    ]
    history.compare([steady, rising, fresh], before, "2026-11-30")
    assert steady.trend == ""
    assert rising.trend.startswith("rising since 2026-11-30")
    assert fresh.trend == "new since 2026-11-30"


def test_previous_skips_snapshots_younger_than_six_hours(tmp_path: Path) -> None:
    now = dt.datetime(2026, 12, 2, 12, 0, tzinfo=dt.UTC)
    (tmp_path / "20261202T100000.json").write_text(json.dumps([{"title": "recent"}]))
    (tmp_path / "20261201T090000.json").write_text(json.dumps([{"title": "yesterday"}]))
    since, stories = history.previous(tmp_path, now) or ("", [])
    assert since == "2026-12-01"
    assert stories == [{"title": "yesterday"}]


def test_record_keeps_a_bounded_history(tmp_path: Path) -> None:
    start = dt.datetime(2026, 11, 1, tzinfo=dt.UTC)
    for day in range(history.KEEP + 5):
        history.record(tmp_path, [story("t", "https://a.example/1", 5)], start + dt.timedelta(days=day))
    assert len(list(tmp_path.glob("*.json"))) == history.KEEP
