import datetime as dt

from social_research import formats
from social_research.models import Item


def post(text: str, likes: int = 10, media: bool = False) -> Item:
    return Item(
        source="linkedin",
        title=text,
        url=f"https://l/{abs(hash(text))}",
        date=dt.date(2026, 11, 30),
        points=likes,
        text=text,
        has_media=media,
    )


def test_names_common_openings() -> None:
    cases = {
        "SEO is dead.\nHere is what replaced it.": "is-dead",
        "In 2021, 65% had room. In 2025, 46%.": "year-compare",
        "Unpopular opinion: cold email works.": "hot-take",
        "5 mistakes I made hiring my first engineer": "number-list",
        "Last week a client called me at 6am.": "story",
        "Stop writing cold emails like this.": "stop-doing",
        "Why do forwarders still use Excel?": "question",
    }
    for text, expected in cases.items():
        assert formats.shape(post(text))[0] == expected, text


def test_a_short_line_on_an_image_is_its_own_shape() -> None:
    assert formats.shape(post("Tag someone who needs this", media=True))[0] == "image-one-liner"


def test_tally_puts_the_most_engaging_shape_first_and_other_last() -> None:
    items = [
        post("SaaS is dead.", 900),
        post("Email is dead.", 700),
        post("Why does this keep happening?", 50),
        post("A plain update about our quarter.", 5000),
    ]
    groups = formats.tally(items)
    assert [g.name for g in groups] == ["is-dead", "question", "other"]
    assert groups[0].items[0].title == "SaaS is dead."
