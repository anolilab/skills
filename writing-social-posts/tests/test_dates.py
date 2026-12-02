import datetime as dt

import pytest

from social_research import dates


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1764633600, dt.date(2025, 12, 2)),
        ("1764633600", dt.date(2025, 12, 2)),
        ("20261123", dt.date(2026, 11, 23)),
        ("2025-07-25T19:56:02.566Z", dt.date(2025, 7, 25)),
        ("Thu Oct 01 18:50:27 +0000 2026", dt.date(2026, 10, 1)),
        ("Mon, 30 Nov 2026 08:00:00 GMT", dt.date(2026, 11, 30)),
    ],
)
def test_reads_every_format_the_sources_send(value: object, expected: dt.date) -> None:
    assert dates.parse(value) == expected


@pytest.mark.parametrize("value", [None, "", "yesterday", "not a date"])
def test_unreadable_values_are_none(value: object) -> None:
    assert dates.parse(value) is None
