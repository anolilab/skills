"""TikTok, Instagram, Threads, and GitHub parsers against their documented shapes."""

import datetime as dt

from social_research.sources import github, instagram, threads, tiktok


def test_tiktok_keyword_search_shape() -> None:
    stats = {"play_count": 1_282_645, "comment_count": 187, "share_count": 2721}
    video = {
        "aweme_id": "7268",
        "desc": "warehouse tour",
        "create_time": 1692280120,
        "url": "https://www.tiktok.com/@a/video/7268",
        "author": {"unique_id": "a"},
        "statistics": stats,
    }
    payload = {"search_item_list": [video]}
    [item] = tiktok.parse(payload)
    assert (item.author, item.points, item.comments) == ("@a", 12_826 + 2721, 187)
    assert item.date == dt.date(2023, 8, 17)


def test_tiktok_window() -> None:
    assert [tiktok.window(d) for d in (1, 7, 30, 90, 180, 365)] == [
        "yesterday",
        "this-week",
        "this-month",
        "last-3-months",
        "last-6-months",
        "all-time",
    ]


def test_instagram_reels_shape() -> None:
    payload = {
        "reels": [
            {
                "shortcode": "DOq6",
                "url": "https://www.instagram.com/reel/DOq6/",
                "caption": "Dogs",
                "owner": {"username": "jane"},
                "taken_at": "2025-09-16T16:56:45.000Z",
                "like_count": 3487,
                "comment_count": 90,
            }
        ]
    }
    [item] = instagram.parse(payload)
    assert (item.author, item.points, item.comments, item.date) == ("@jane", 3487, 90, dt.date(2025, 9, 16))


def test_threads_builds_the_post_url() -> None:
    payload = {
        "posts": [
            {
                "code": "DLF",
                "caption": {"text": "hello"},
                "like_count": 5419,
                "taken_at": 1750359780,
                "user": {"username": "mahtab"},
            }
        ]
    }
    [item] = threads.parse(payload)
    assert item.url == "https://www.threads.com/@mahtab/post/DLF"
    assert item.points == 5419


def test_github_repository_shape() -> None:
    payload = {
        "items": [
            {
                "full_name": "o/r",
                "description": "fast thing",
                "html_url": "https://github.com/o/r",
                "created_at": "2026-11-20T10:00:00Z",
                "stargazers_count": 900,
                "forks_count": 30,
                "owner": {"login": "o"},
            }
        ]
    }
    [item] = github.parse(payload)
    assert (item.title, item.points, item.date) == ("o/r: fast thing", 900, dt.date(2026, 11, 20))
