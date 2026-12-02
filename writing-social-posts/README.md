# writing-social-posts

Researches what your industry discussed in the last 30 days and writes social posts that
reach people who do not follow you yet, then turns them into clients. LinkedIn first,
also X, Instagram, TikTok, Threads, and Bluesky. It never invents your results or your
experience.

```bash
npx skills add anolilab/skills --skill writing-social-posts
```

or, in Claude Code:

```
/plugin marketplace add anolilab/skills
/plugin install writing-social-posts@anolilab
```

The research script runs with [uv](https://docs.astral.sh/uv/). Install it once with
`brew install uv` or the installer on its site; the script installs its own
dependencies on first use.

## How it thinks

Every post gets one job, and the jobs are balanced over weeks:

| Job | Share | What it does |
| --- | --- | --- |
| Growth | 40% | Reaches strangers by borrowing something they already care about: news, a known brand, a known person, a format that is spreading, a strong belief, a joke |
| Authority | 30% | Shows your method, so readers decide you can help them |
| Conversion | 20% | Makes the offer: a case, a result, a call |
| Personal | 10% | Shows the person behind the work |

Each post sits one step above what your buyer already knows, and states your own point.
A summary of the news is not a post; your take on what it means for the buyer is.

## Using it

Ask in plain words. Some examples, with what happens:

**"What should I post this week?"**
Reads your posting log, sees which job is short (say, no growth posts in a month),
researches your field, and proposes three to five posts with a format and a one-line
angle each. You pick one and it writes it.

**"Turn this news into a LinkedIn post: \<link or pasted text\>"**
Writes a news jacking post: the news in one line, what most people will take from it,
what it means for your buyer, one thing to do this week. It writes the body first, then
pulls the sharpest line to the top and gives you three opening lines in different hook
formats (dense, punchy plus context, single-line bomb, stacked), the sources with dates, who to tag, and a row for your log.

**"Write a hot take about cold email"**
Asks what you actually believe first, because a take you do not hold is not one to post.

**"Turn content/blog/pricing.md into posts"**
Pulls three to five standalone posts with different jobs out of the article, keeps its
numbers exactly, and suggests an order over two to three weeks.

**"Give me comment ideas for these posts"**
Drafts one comment per post that adds an example, a number, or a reasoned disagreement.
No pitch, no link, and it never posts or automates anything for you.

**"How are my posts doing?"**
Summarises `.agents/social-log.md`: your mix against the 40/30/20/10 target, and median
reach and out-of-network share per job and per format.

**"Which post formats are working in logistics right now?"**
Runs `formats`: groups the most engaging LinkedIn and X posts in the field by the shape of
their opening ("X is dead", year comparisons, numbered lists, an image with one line) and
shows which shapes many posts use with high engagement. Needs a ScrapeCreators key.

**"Write a post recommending Tourly; I get a commission"**
Starts the post with "Werbung" or "Anzeige" (or "Ad" in English markets), keeps the
affiliate link out of the body, and states the commission plainly.

**"Review my LinkedIn profile"**
Rewrites the headline (the problem you solve and for whom, in your buyer's words) and
the about section (problem, solution, proof, call to action), and points the featured
section and custom button at something you own. Your profile is the landing page every
post and comment sends people to.

**"Make a carousel from this framework"**
Writes the slides, then renders them from HTML with Playwright and joins them into the
PDF LinkedIn expects.

German works the same way: "Schreib mir einen LinkedIn Beitrag zu ..." gets a post
written natively in German, with du or Sie as your context file says.

## Files it keeps in your project

| File | What it holds |
| --- | --- |
| `.agents/social-context.md` | You, your buyer and what they already know, your offer, voice, platforms, a watch list of topics, people, and brands, and example posts for style. Created on first use from what your repo shows; it asks for the rest in one message. |
| `.agents/social-log.md` | One row per published post: date, platform, job, format, link, impressions, out-of-network share. You paste the numbers from the post's analytics. |

## The research script

You rarely run it yourself; the skill does. To try it directly:

```bash
uv run <skill-dir>/scripts/research.py doctor                     # which sources are ready
uv run <skill-dir>/scripts/research.py search "vibe coding" --days 14
uv run <skill-dir>/scripts/research.py discover --field "freight forwarding" --subreddits logistics
uv run <skill-dir>/scripts/research.py person "Jane Doe" --x-handle janedoe
uv run <skill-dir>/scripts/research.py search "KI Mittelstand" --sources news --lang de
```

`<skill-dir>` is `skills/writing-social-posts` inside the installed plugin. Two more commands:

```bash
uv run <skill-dir>/scripts/research.py formats --field "freight forwarding"   # shapes that spread
uv run <skill-dir>/scripts/research.py person "Jane Doe" --linkedin-url https://www.linkedin.com/in/janedoe
```

Every run is remembered, so the next run of the same query six hours or more later marks
stories `new since <date>` or `rising since <date>`. It groups the
same story across sources and ranks stories by engagement, newest first. A real run:

```text
# vibe coding: since 2026-11-18

Sources: hn 4; news 4
LinkedIn was not searched, so stories cannot be checked against it.

1. Top Treasury Official Is Too Busy Vibe Coding a Crappy Video Game Clone Instead of Addressing a Historic Hack
   [hn, news] momentum 134
   news: 2026-11-27 · Futurism
   https://news.google.com/rss/articles/CBMiiwFBVV95...
   also hn: https://github.com/samcorcos/legatum/issues/147 (2026-11-25 · aanet · 154 pts · 51 comments)
   also news: https://news.google.com/rss/articles/CBMirwFBVV95... (2026-11-25 · Gizmodo)

2. Vibe-Coding Missiles and Anti-Terrorism Regulation
   [news] momentum 96
   news: 2026-12-02 · The Regulatory Review
```

With LinkedIn searched, a story that moves elsewhere but has no LinkedIn match among the
results kept is marked `not found on LinkedIn`. Treat it as a likely opening for news
jacking, not as proof that nobody on LinkedIn has seen it: the search covers only what
Google indexed. Other options: `--json`, `--transcripts 2` for YouTube captions,
`--no-cache`, `--limit`, `--top`.

### Sources and keys

| Source | Needs | Runs |
| --- | --- | --- |
| Hacker News, Google News, YouTube | nothing | by default |
| Reddit | nothing; `SCRAPECREATORS_API_KEY` as a fallback where Reddit blocks the network | by default |
| LinkedIn | `SCRAPECREATORS_API_KEY` | by default when the key is set |
| X | `X_BEARER_TOKEN` (last seven days) or `SCRAPECREATORS_API_KEY` | by default when a key is set |
| Bluesky | `BSKY_HANDLE` and `BSKY_APP_PASSWORD` | by default when set |
| TikTok, Instagram, Threads | `SCRAPECREATORS_API_KEY` | only with `--sources` |
| GitHub | nothing; `GITHUB_TOKEN` raises the rate limit | only with `--sources` |

One [ScrapeCreators](https://scrapecreators.com) key covers LinkedIn, X, TikTok,
Instagram, Threads, and the Reddit fallback; it starts with free credits, then pay as
you go. Set keys in your shell or your agent's environment, never in the chat. Answers
are cached for six hours in `~/.cache/writing-social-posts`, except Bluesky's, which are
fetched fresh each run.

## Checking a post

Before a post is handed over, the skill runs `post_check.py` on it. You can too:

```bash
python3 <skill-dir>/scripts/post_check.py post.md --platform linkedin --lang de
```

It reports the shared style errors (dashes, stock phrases, "it's not X, it's Y", German
typography) and the post problems: over the platform's length limit, an opening too long
for "see more", links in the body, too many hashtags or emoji, stacked one-line
paragraphs, engagement bait, a leftover `TODO(author)` marker, and paid content without a
label (pass `--paid` to make that an error). It exits 1 on errors.

## What it will not do

- Invent client stories, numbers, quotes, or "I tried". It leaves a
  `[TODO(author): ...]` marker for you to fill in.
- Post, schedule, like, comment, or message on your behalf, or suggest tools that do.
- Write blog articles (use `writing-articles`) or ad copy.
- Present a third-party number without its source and date.
- Publish paid, sponsored, or affiliate content without the label your market requires.

## Troubleshooting

| Symptom | Cause |
| --- | --- |
| `reddit failed (reddit refused this network (HTTP 403))` | Reddit blocks many cloud and VPN addresses. Run it from a home connection or set `SCRAPECREATORS_API_KEY`. |
| `news failed (HTTP 429)` | Google News rate-limits bursts. Wait a minute; repeat runs read the cache. |
| `linkedin skipped` | No `SCRAPECREATORS_API_KEY`. Without it the `not found on LinkedIn` flag cannot appear. |
| `uv: command not found` | Install uv; see above. |

## Development

The scripts live in `skills/writing-social-posts/scripts/`. Tool versions are pinned in
`uv.lock`:

```bash
cd writing-social-posts
uv run ruff check . && uv run ruff format --check .
uv run ty check skills tests
uv run pytest
```

`style_check.py` and the `disclosure`, `german`, and `english` references are shared with
`writing-articles`: edit them in the repository's `shared/` folder and run
`python3 scripts/sync-shared.py`. `research.py` declares its runtime dependencies inline; `tests/test_dependencies.py`
fails when they drift from `pyproject.toml`. Eval cases and how to run them are in
[evals/README.md](evals/README.md).
