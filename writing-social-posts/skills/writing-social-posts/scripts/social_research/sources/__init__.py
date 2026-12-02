"""One module per source. Each has parse(payload) and an async fetch(ctx, query)."""

from __future__ import annotations

import datetime as dt
import os
from dataclasses import dataclass, field

from ..net import Net


class Skip(Exception):
    """The source cannot run here: a missing key, or a mode it does not support."""


class Failed(Exception):
    """The source ran and could not answer, as opposed to answering with no results."""


@dataclass
class Context:
    net: Net
    since: dt.date
    limit: int
    lang: str = "en"
    subreddits: list[str] = field(default_factory=list)
    x_handle: str = ""
    transcripts: int = 0

    @property
    def days(self) -> int:
        return max(1, (dt.date.today() - self.since).days)


def env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise Skip(f"{name} is not set")
    return value
