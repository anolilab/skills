"""Parsers against the response shapes the services document."""

import asyncio
import datetime as dt

import pytest

from social_research.net import Net
from social_research.sources import Context, Skip, bluesky, hn, linkedin, news, reddit, x


def test_hn_links_the_story_and_its_discussion() -> None:
    items = hn.parse(
        {
            "hits": [
                {
                    "objectID": "42",
                    "title": "Show HN: X",
                    "url": "https://x.dev",
                    "created_at_i": 1764633600,
                    "points": 180,
                    "num_comments": 80,
                    "author": "a",
                }
            ]
        }
    )
    assert items[0].url == "https://x.dev"
    assert items[0].text == "discussion: https://news.ycombinator.com/item?id=42"
    assert items[0].engagement == 180 + 2 * 80


def test_hn_falls_back_to_the_discussion_for_text_posts() -> None:
    items = hn.parse({"hits": [{"objectID": "7", "title": "Ask HN", "url": None, "created_at_i": 1764633600}]})
    assert items[0].url == "https://news.ycombinator.com/item?id=7"


def test_linkedin_reads_the_documented_post_shape() -> None:
    payload = {
        "posts": [
            {
                "url": "https://www.linkedin.com/posts/a",
                "datePublished": "2025-07-25T19:56:02.566Z",
                "description": "There's way too much hype about AI agents.",
                "author": {"name": "Aakash Gupta", "followers": 313422},
                "comments": [{"author": "L", "text": "t"}],
                "likeCount": 217,
                "commentCount": 25,
            }
        ]
    }
    [item] = linkedin.parse(payload)
    assert (item.author, item.points, item.comments) == ("Aakash Gupta", 217, 25)
    assert item.date == dt.date(2025, 7, 25)


def test_linkedin_profile_keeps_only_the_persons_own_posts() -> None:
    payload = {
        "name": "Austen Allred",
        "recentPosts": [
            {"title": "Super excited...", "activityType": "Posted by Austen Allred", "link": "https://l/p1"},
            {"title": "Great read", "activityType": "Shared by Austen Allred", "link": "https://l/p2"},
        ],
        "activity": [{"title": "Super excited...", "activityType": "Posted by Austen Allred", "link": "https://l/p1"}],
    }
    [own] = linkedin.parse_profile(payload)
    assert (own.url, own.author) == ("https://l/p1", "Austen Allred")
    full = linkedin.parse_post(
        {
            "description": "Full text of the post",
            "datePublished": "2026-11-20T10:00:00Z",
            "likeCount": 210,
            "commentCount": 17,
        },
        own,
    )
    assert (full.text, full.points, full.date) == ("Full text of the post", 210, dt.date(2026, 11, 20))


def test_linkedin_bucket_covers_the_window() -> None:
    assert [linkedin.bucket(d) for d in (1, 5, 30, 90, 366)] == [
        "last-day",
        "last-week",
        "last-month",
        "last-year",
        "last-year",
    ]


def test_linkedin_refuses_windows_longer_than_a_year(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SCRAPECREATORS_API_KEY", "test")
    ctx = Context(net=Net(), since=dt.date.today() - dt.timedelta(days=400), limit=5)
    try:
        with pytest.raises(Skip, match="one year"):
            asyncio.run(linkedin.fetch(ctx, "pricing"))
    finally:
        asyncio.run(ctx.net.close())


def test_x_scrapecreators_shape() -> None:
    payload = {
        "posts": [
            {
                "url": "https://x.com/code_rams/status/1",
                "legacy": {
                    "created_at": "Thu Oct 01 18:50:27 +0000 2026",
                    "full_text": "AI agents are checking your pricing page",
                    "favorite_count": 11,
                    "retweet_count": 1,
                    "reply_count": 4,
                    "quote_count": 0,
                },
            }
        ]
    }
    [item] = x.parse_scrapecreators(payload)
    assert (item.author, item.points, item.comments) == ("@code_rams", 13, 4)


def test_x_api_shape() -> None:
    payload = {
        "data": [
            {
                "id": "9",
                "text": "hi",
                "author_id": "1",
                "created_at": "2026-11-30T10:00:00Z",
                "public_metrics": {"like_count": 5, "retweet_count": 2, "reply_count": 1, "quote_count": 1},
            }
        ],
        "includes": {"users": [{"id": "1", "username": "jane"}]},
    }
    [item] = x.parse_x_api(payload)
    assert item.url == "https://x.com/jane/status/9"
    assert item.points == 10


def test_x_query_includes_the_handle() -> None:
    assert x.compose("pricing", "jane") == "from:jane pricing"
    assert x.compose("", "jane") == "from:jane"


def test_reddit_listing_and_fallback_shapes() -> None:
    post = {
        "title": "T",
        "permalink": "/r/a/comments/1/t/",
        "created_utc": 1764633600,
        "score": 50,
        "num_comments": 10,
        "subreddit": "a",
    }
    listing = {"data": {"children": [{"data": post}]}}
    assert reddit.parse_listing(listing)[0].url == "https://www.reddit.com/r/a/comments/1/t/"
    fallback = {
        "posts": [
            {
                "title": "T",
                "url": "https://www.reddit.com/r/b/x/",
                "created_utc": 1764633600,
                "score": 3,
                "num_comments": 1,
                "subreddit": "b",
            }
        ]
    }
    assert reddit.parse_scrapecreators(fallback)[0].author == "r/b"


def test_reddit_window() -> None:
    assert [reddit.window(d) for d in (1, 7, 30, 200)] == ["day", "week", "month", "year"]


def test_bluesky_builds_the_post_url() -> None:
    payload = {
        "posts": [
            {
                "uri": "at://did:plc:1/app.bsky.feed.post/3abc",
                "author": {"handle": "jane.bsky.social"},
                "record": {"text": "hello", "createdAt": "2026-11-30T10:00:00Z"},
                "likeCount": 4,
                "repostCount": 1,
                "replyCount": 2,
            }
        ]
    }
    [item] = bluesky.parse(payload)
    assert item.url == "https://bsky.app/profile/jane.bsky.social/post/3abc"


FEED = """<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>KI-Agenten bei Lkw Walter - DVZ</title><link>https://news.google.com/a</link>
<pubDate>Mon, 16 Nov 2026 08:00:00 GMT</pubDate><source url="https://dvz.de">DVZ</source></item>
<item><title>Second - Other</title><link>https://news.google.com/b</link>
<pubDate>Mon, 16 Nov 2026 08:00:00 GMT</pubDate><source url="https://o.de">Other</source></item>
</channel></rss>"""


def test_news_strips_the_publisher_and_ranks_by_position() -> None:
    first, second = news.parse(FEED, limit=5)
    assert (first.title, first.author) == ("KI-Agenten bei Lkw Walter", "DVZ")
    assert first.points > second.points


def test_news_region_follows_the_language() -> None:
    assert news.region("de") == ("de", "DE")
    assert news.region("en-GB") == ("en", "GB")
    assert news.region("en") == ("en", "US")
