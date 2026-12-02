from __future__ import annotations

import datetime as dt
from dataclasses import asdict, dataclass, field


@dataclass
class Item:
    source: str
    title: str
    url: str
    date: dt.date | None
    points: int = 0
    comments: int = 0
    author: str = ""
    text: str = ""
    views: int = 0
    has_media: bool = False
    score: float = 0.0

    def __post_init__(self) -> None:
        self.title = " ".join((self.title or "").split())[:300]
        self.text = " ".join((self.text or "").split())[:600]
        self.points = int(self.points or 0)
        self.comments = int(self.comments or 0)

    @property
    def engagement(self) -> int:
        return self.points + 2 * self.comments

    def to_dict(self) -> dict:
        data = asdict(self)
        data["date"] = self.date.isoformat() if self.date else None
        return data


@dataclass
class Story:
    """The same subject seen in one or more sources."""

    items: list[Item] = field(default_factory=list)
    trend: str = ""

    @property
    def lead(self) -> Item:
        return max(self.items, key=lambda i: i.score)

    @property
    def sources(self) -> list[str]:
        return sorted({i.source for i in self.items})

    @property
    def momentum(self) -> float:
        best_per_source: dict[str, float] = {}
        for item in self.items:
            best_per_source[item.source] = max(best_per_source.get(item.source, 0.0), item.score)
        return sum(best_per_source.values()) * (1 + 0.25 * (len(best_per_source) - 1))


@dataclass
class SourceReport:
    name: str
    status: str  # "ok", "skipped", or "failed"
    detail: str = ""
    count: int = 0
