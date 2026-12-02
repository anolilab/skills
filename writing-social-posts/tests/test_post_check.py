import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parents[1] / "skills/writing-social-posts/scripts"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("post_check", SCRIPTS / "post_check.py")
assert spec and spec.loader
post_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(post_check)


def codes(text: str, platform: str = "linkedin", lang: str = "en", paid: bool = False) -> set[str]:
    return {f.code for f in post_check.post_findings(text, platform, lang, paid)}


def test_a_clean_post_has_no_findings() -> None:
    text = "Most forwarders do not need AI for order intake.\n\nThey need one place where every order lands."
    assert codes(text) == set()


@pytest.mark.parametrize(
    ("text", "platform", "code"),
    [
        ("x" * 281, "x", "too-long"),
        ("A" * 250 + "\n\nrest", "linkedin", "past-fold"),
        ("Read it: https://example.com/post", "linkedin", "link-in-body"),
        ("Point. #a #b #c #d", "linkedin", "hashtags"),
        ("Point 🚀🚀🚀", "linkedin", "emoji"),
        ("Point.\n\nAgree?", "linkedin", "engagement-bait"),
        ("Point. [TODO(author): number]", "linkedin", "author-marker"),
        ("Short.\n\nShort.\n\nShort.\n\nShort.\n\nShort.\n\nShort.", "linkedin", "broetry"),
    ],
)
def test_flags_each_post_problem(text: str, platform: str, code: str) -> None:
    assert code in codes(text, platform)


def test_the_fold_depends_on_rendered_width_not_characters() -> None:
    narrow = "i" * 200
    wide = "W" * 120
    assert post_check.mobile_lines(narrow) <= 3
    assert post_check.mobile_lines(wide) > 3
    assert "past-fold" not in codes(narrow)
    assert "past-fold" in codes(wide)


def test_links_are_fine_on_bluesky() -> None:
    assert "link-in-body" not in codes("Read it: https://example.com/post", "bluesky")


def test_paid_posts_need_the_label_first() -> None:
    assert "paid-label" in codes("Great tool, use code SAVE10.", lang="en", paid=True)
    assert "paid-label" not in codes("Werbung: Ein gutes Tool.", lang="de", paid=True)
    assert "paid-label" not in codes("Ad: a good tool.", lang="en", paid=True)


def test_unlabelled_codes_and_affiliate_links_look_paid() -> None:
    assert "paid-hint" in codes("Mit dem Rabattcode SPAR10 günstiger.", lang="de")
    assert "paid-hint" in codes("Get it here: https://shop.example/x?ref=jane", "bluesky")
