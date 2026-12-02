#!/usr/bin/env python3
"""Mechanical check for a social post before it is handed over.

Runs the shared style checker (dashes, stock phrases, contrast reveals, typography) and
adds what only a post needs: the platform's length limit, an opening that fits in the
phone lines shown before "see more" (estimated from rendered width, not characters),
links in the body, hashtag and emoji counts, stacked one-line paragraphs, engagement
bait, author markers left in, and a missing paid label.

Exit status: 1 when any error is found, 0 otherwise. Warnings are leads, not verdicts.

    python3 post_check.py post.md --platform linkedin
    python3 post_check.py post.md --platform x --lang en --paid --format json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from style_check import Finding, check

LIMITS = {"linkedin": 3000, "x": 280, "threads": 500, "bluesky": 300, "instagram": 2200, "tiktok": 4000}
# Mobile lines shown before "see more"; reported by creators, not documented by the platforms.
FOLD_LINES = {"linkedin": 3, "instagram": 2}
# A phone line holds about this many width units, where an average lowercase letter is one.
LINE_UNITS = 42.0
NARROW = set("iljt|!.,:;'`f()[] ")
WIDE = set("mwMW@%")
MAX_HASHTAGS = {"linkedin": 3, "x": 2, "instagram": 5, "threads": 3, "bluesky": 3, "tiktok": 5}
# Platforms where a link in the body costs reach or cannot be clicked.
LINK_SHY = {"linkedin", "instagram", "x", "tiktok"}

URL = re.compile(r"https?://\S+|\bwww\.\S+")
HASHTAG = re.compile(r"(?<![\w#])#\w+")
EMOJI = re.compile("[\U0001f300-\U0001faff☀-➿⭐⭕]")
MARKER = re.compile(r"TODO\(author\)")
BAIT = re.compile(
    r"\b(?:agree\?|thoughts\?|comment (?:yes|below|'\w+')|tag (?:someone|a friend)|like if|repost if"
    r"|kommentiere (?:ja|unten)|markiere jemanden)",
    re.IGNORECASE,
)
PAID_LABEL = {
    "de": re.compile(r"^\s*(?:werbung|anzeige|bezahlte partnerschaft)\b", re.IGNORECASE),
    "en": re.compile(r"^\s*(?:ad|advert(?:isement)?|sponsored|paid partnership)\b", re.IGNORECASE),
}
PAID_HINT = re.compile(
    r"[?&](?:ref|aff|affiliate|tag|partner)=|\b(?:rabattcode|gutscheincode|discount code|promo code|use code"
    r"|in kooperation mit|sponsored by|gesponsert von|affiliate)\b",
    re.IGNORECASE,
)


def width(text: str) -> float:
    """Approximate rendered width: the cut depends on pixels, not characters."""
    total = 0.0
    for char in text:
        if char in NARROW:
            total += 0.5
        elif char in WIDE:
            total += 1.5
        elif EMOJI.match(char):
            total += 2.0
        elif char.isupper() or char.isdigit():
            total += 1.2
        else:
            total += 1.0
    return total


def mobile_lines(paragraph: str) -> int:
    return sum(max(1, -(-int(width(line)) // int(LINE_UNITS))) for line in paragraph.split("\n"))


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def post_findings(text: str, platform: str, lang: str, paid: bool) -> list[Finding]:
    found: list[Finding] = []
    body = text.strip()

    if len(body) > LIMITS[platform]:
        found.append(Finding(1, "error", "too-long", f"{len(body)} characters; {platform} allows {LIMITS[platform]}"))

    opening = re.split(r"\n\s*\n", body, maxsplit=1)[0]
    if platform in FOLD_LINES and (lines := mobile_lines(opening)) > FOLD_LINES[platform]:
        found.append(
            Finding(
                1,
                "warn",
                "past-fold",
                f"the opening needs about {lines} phone lines; about {FOLD_LINES[platform]} show before 'see more'",
            )
        )

    if platform in LINK_SHY:
        found.extend(
            Finding(
                line_of(body, m.start()),
                "warn",
                "link-in-body",
                "link in the post body; put it in the first comment",
                m.group(0)[:60],
            )
            for m in URL.finditer(body)
        )

    tags = HASHTAG.findall(body)
    if len(tags) > MAX_HASHTAGS[platform]:
        found.append(Finding(1, "warn", "hashtags", f"{len(tags)} hashtags; use at most {MAX_HASHTAGS[platform]}"))

    emoji = EMOJI.findall(body)
    if len(emoji) > 2:
        found.append(
            Finding(1, "warn", "emoji", f"{len(emoji)} emoji; keep the author's own habit, usually none or one")
        )

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    one_liners = [p for p in paragraphs if "\n" not in p and len(p) < 80 and len(re.findall(r"[.!?](?:\s|$)", p)) <= 1]
    if len(paragraphs) >= 6 and len(one_liners) / len(paragraphs) >= 0.7:
        found.append(Finding(1, "warn", "broetry", "most paragraphs are one short line; join related lines"))

    found.extend(
        Finding(
            line_of(body, m.start()),
            "warn",
            "engagement-bait",
            "engagement bait; ask a real question or end on the point",
            m.group(0),
        )
        for m in BAIT.finditer(body)
    )
    found.extend(
        Finding(
            line_of(body, m.start()), "error", "author-marker", "an author marker is still in the post; it is a draft"
        )
        for m in MARKER.finditer(body)
    )

    labelled = bool(PAID_LABEL[lang].match(body))
    if paid and not labelled:
        label = '"Werbung" or "Anzeige"' if lang == "de" else '"Ad"'
        found.append(Finding(1, "error", "paid-label", f"paid content must start with {label}"))
    elif not paid and not labelled and (m := PAID_HINT.search(body)):
        found.append(
            Finding(
                line_of(body, m.start()),
                "warn",
                "paid-hint",
                "looks paid (a code, an affiliate link, a partnership); label it if it is",
                m.group(0),
            )
        )
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("file", type=Path)
    parser.add_argument("--platform", choices=sorted(LIMITS), default="linkedin")
    parser.add_argument("--lang", choices=["de", "en"], help="force a language instead of detecting it")
    parser.add_argument("--paid", action="store_true", help="the post is paid, sponsored, or has affiliate links")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args()

    lang, found = check(args.file, args.lang)
    found += post_findings(args.file.read_text(encoding="utf-8"), args.platform, lang, args.paid)
    found.sort(key=lambda f: (f.line, f.level != "error"))

    if args.format == "json":
        print(
            json.dumps(
                {"file": str(args.file), "lang": lang, "findings": [asdict(f) for f in found]},
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        for f in found:
            suffix = f"  [{f.excerpt}]" if f.excerpt else ""
            print(f"{args.file}:{f.line}: {f.level} {f.code}: {f.message}{suffix}")
        errors = sum(f.level == "error" for f in found)
        print(f"{args.file}: {errors} error(s), {len(found) - errors} warning(s), {lang}, {args.platform}")
    return 1 if any(f.level == "error" for f in found) else 0


if __name__ == "__main__":
    sys.exit(main())
