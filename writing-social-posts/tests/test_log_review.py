import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "skills/writing-social-posts/scripts/log_review.py"
spec = importlib.util.spec_from_file_location("log_review", SCRIPT)
assert spec and spec.loader
log_review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(log_review)


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        ("12.400", 12400),
        ("12,400", 12400),
        ("3,1k", 3100),
        ("3.1k", 3100),
        ("81%", 81),
        ("8.5%", 8.5),
        ("8,5%", 8.5),
        ("640", 640),
        ("", None),
        (".", None),
        ("1.2.3k", None),
    ],
)
def test_number_reads_german_and_english_formats(cell: str, expected: float | None) -> None:
    assert log_review.number(cell) == expected


def test_rows_read_the_log_table() -> None:
    table = "| Date | Job | Impressions |\n|---|---|---|\n| 2026-11-03 | Growth | 12.400 |\n"
    assert log_review.rows(table) == [{"date": "2026-11-03", "job": "Growth", "impressions": "12.400"}]
