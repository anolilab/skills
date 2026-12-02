# Hooks

The opening has two readers: the person deciding whether to tap "see more", and the
ranking system. Creators report that LinkedIn's system reads roughly the first 40 to 50
words when it decides whom to show a post to, so slow setup there costs reach before
anyone reads it.

## Contents

- Write the hook last
- The gap
- Four formats
- Fitting before "see more"

## Write the hook last

Write the whole post first: the story, the numbers, the point. Then read it back and
find the sharpest line already in it, and move that line to the top. If no line in the
post is worth pulling up, the post is the problem, not the hook; fix the post.

## The gap

Every working hook opens a gap between what the reader expects and what the post
claims. The format is packaging; the gap is the engine. A hook that only summarises,
explains, or sets up ("Today I want to talk about...") opens no gap and no format will
save it.

## Four formats

Offer the author options from different formats, not three versions of one.

| Format | Shape | Use when |
| --- | --- | --- |
| Dense | One block, no line breaks, filling about three mobile lines before the cut | The hook needs context to land: a number, a story setup, a claim that takes a full sentence |
| Punchy plus context | A short, hard first line, a blank line, then one line of context | The default, and the most common in posts that travel. The first line provokes; the second earns the click by deepening, twisting, or setting up a cliffhanger |
| Single-line bomb | One sentence, then a blank line before the rest | The line is strong enough alone. Highest variance: when it misses, the post is dead |
| Stacked | Two to four short parallel lines: before and after, a timeline, escalating numbers, repeated doubts | The pattern itself creates the pull; every line must belong to the series |

Once the four feel natural, mixing them is fine. The punchy line never explains,
summarises, or hedges; that is the context line's job, or the body's.

## Fitting before "see more"

The cut depends on how wide the text renders on a phone, not on a character count: a
line of capital letters and "w" wraps far sooner than one of "i" and "l". Check on
mobile width, where about three lines show on LinkedIn. `scripts/post_check.py`
estimates the rendered lines and warns when the opening runs past them. A single-line
bomb needs a blank line after it, or the next sentence joins its line on mobile.
