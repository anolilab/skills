import datetime as dt

from social_research import rank, report
from social_research.models import Item, Story

TODAY = dt.date(2026, 12, 2)


def item(source: str, title: str, points: int = 10, days_old: int = 0, url: str = "") -> Item:
    return Item(
        source=source,
        title=title,
        url=url or f"https://{source}/{title}",
        date=TODAY - dt.timedelta(days_old),
        points=points,
    )


def test_scores_are_relative_to_the_source() -> None:
    items = [item("hn", "a", 50), item("reddit", "b", 5000)]
    rank.score(items, today=TODAY)
    assert items[0].score == items[1].score == 100


def test_older_items_score_lower() -> None:
    fresh, old = item("hn", "a", 100), item("hn", "b", 100, days_old=14)
    rank.score([fresh, old], today=TODAY)
    assert old.score == fresh.score / 4


def test_groups_one_story_across_sources_ignoring_the_query() -> None:
    items = [
        item("news", "Top Treasury Official Is Too Busy Vibe Coding a Video Game Clone"),
        item("hn", "Treasury CIO Vibe Codes Video Game Amid Cyberattack"),
        item("news", "Has vibe coding made open source the new normal for synths?"),
    ]
    rank.score(items, today=TODAY)
    stories = rank.group(items, query="vibe coding")
    assert [len(s.items) for s in stories] == [2, 1]
    assert stories[0].sources == ["hn", "news"]


def test_unrelated_titles_stay_apart() -> None:
    items = [item("hn", "Rust compiler gets faster builds"), item("hn", "Python packaging with uv explained")]
    rank.score(items, today=TODAY)
    assert len(rank.group(items)) == 2


def test_dedupe_drops_tracking_parameters_within_a_source() -> None:
    a = item("news", "a", url="https://example.com/post?utm_source=x")
    b = item("news", "b", url="https://example.com/post/")
    assert rank.dedupe([a, b]) == [a]


def test_dedupe_keeps_identity_parameters() -> None:
    a = item("hn", "a", url="https://news.ycombinator.com/item?id=7")
    b = item("hn", "b", url="https://news.ycombinator.com/item?id=8")
    v1 = item("youtube", "c", url="https://www.youtube.com/watch?v=one")
    v2 = item("youtube", "d", url="https://www.youtube.com/watch?v=two")
    assert rank.dedupe([a, b, v1, v2]) == [a, b, v1, v2]


def test_the_same_url_from_two_sources_is_one_story_with_both() -> None:
    link = "https://www.linkedin.com/posts/jane_pricing"
    hn_item = item("hn", "Jane on pricing pages", url=link)
    li_item = item("linkedin", "Most pricing pages are written for the wrong reader", url=link + "/")
    items = rank.dedupe([hn_item, li_item])
    rank.score(items, today=TODAY)
    [story] = rank.group(items)
    assert story.sources == ["hn", "linkedin"]


def test_linkedin_gap_needs_a_linkedin_search() -> None:
    story = Story(items=[item("hn", "x"), item("x", "x")])
    assert report.linkedin_gap(story, linkedin_ran=True)
    assert not report.linkedin_gap(story, linkedin_ran=False)
    assert not report.linkedin_gap(Story(items=[item("linkedin", "x")]), linkedin_ran=True)


def test_a_video_with_no_views_shows_zero_views() -> None:
    video = Item(source="youtube", title="t", url="u", date=TODAY, views=0)
    assert "0 views" in report.describe(video)


def test_momentum_rewards_more_sources() -> None:
    one = Story(items=[item("hn", "a")])
    two = Story(items=[item("hn", "a"), item("news", "a")])
    for story in (one, two):
        rank.score(story.items, today=TODAY)
    assert two.momentum > one.momentum
