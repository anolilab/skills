from __future__ import annotations

import datetime as dt
import email.utils
from collections.abc import Callable

X_FORMAT = "%a %b %d %H:%M:%S %z %Y"


def _from_timestamp(seconds: float) -> dt.date:
    return dt.datetime.fromtimestamp(seconds, dt.UTC).date()


def _compact(text: str) -> dt.date | None:
    if text.isdigit() and len(text) == 8:
        return dt.datetime.strptime(text, "%Y%m%d").replace(tzinfo=dt.UTC).date()
    return None


def _timestamp(text: str) -> dt.date | None:
    return _from_timestamp(int(text)) if text.isdigit() else None


def _iso(text: str) -> dt.date | None:
    try:
        return dt.datetime.fromisoformat(text.replace("Z", "+00:00")).date()
    except ValueError:
        return None


def _x(text: str) -> dt.date | None:
    try:
        return dt.datetime.strptime(text, X_FORMAT).date()
    except ValueError:
        return None


def _rfc2822(text: str) -> dt.date | None:
    try:
        return email.utils.parsedate_to_datetime(text).date()
    except (TypeError, ValueError):
        return None


READERS: tuple[Callable[[str], dt.date | None], ...] = (_compact, _timestamp, _iso, _x, _rfc2822)


def parse(value: object) -> dt.date | None:
    """Read a date from a Unix timestamp, ISO 8601, RFC 2822, X's format, or YYYYMMDD."""
    if value is None or value == "":
        return None
    if isinstance(value, int | float):
        return _from_timestamp(value)
    text = str(value).strip()
    for reader in READERS:
        if (date := reader(text)) is not None:
            return date
    return None
