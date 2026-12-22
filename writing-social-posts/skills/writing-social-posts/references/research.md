# Research

The bundled research script finds what people discussed in a recent window, groups
the same story across sources, and ranks the stories. It runs with `uv`, which
installs its few dependencies on first use. `<skill-dir>` is the directory holding
`SKILL.md`.

## Contents

- Setup
- Commands by post format
- Formats that spread
- What is new or rising
- Sources and keys
- Reading the output
- Queries
- Without either

## Setup

The script needs `uv`. When `uv --version` fails, ask the user to install it
(`brew install uv`, or the installer on docs.astral.sh/uv) rather than installing it
yourself. Check which sources are ready:

```bash
uv run <skill-dir>/scripts/research.py doctor
```

Never ask the user to paste a key into the conversation; they set it in their shell
or their agent's environment.

## Commands by post format

| Post | Command |
|---|---|
| "What should I post" | `uv run <skill-dir>/scripts/research.py discover --field "<the buyer's field>" --subreddits <their communities>` |
| News jacking, trend riding | `uv run <skill-dir>/scripts/research.py search "<topic>" --days 30` |
| Name jacking | `uv run <skill-dir>/scripts/research.py person "<full name>" --x-handle <handle>` |
| The author's own voice | `person "<author>" --linkedin-url <their profile URL>`, which adds their own LinkedIn posts (the first three in full) |
| Trend riding | `uv run <skill-dir>/scripts/research.py formats --field "<the buyer's field>"` |
| Brand jacking | `search "<brand> <what they did>"` |
| Hot take | `search "<topic>"`, then open the threads with the most comments |
| A talk or video to quote | add `--transcripts 2` to fetch captions for the two most engaged videos among the recent results kept |

Useful options: `--lang de` for German news and captions, `--sources hn,news` to
limit sources, `--json` for machine-readable output, `--no-cache` to bypass the
six-hour cache. Run two or three searches with different phrasings (the buyer's words,
the field's jargon, the company or person) rather than one broad one. Take the
topics, communities, and names from the context file's watch list.

## Formats that spread

`formats` reads the most engaging LinkedIn and X posts in the field and groups them by
the shape of their opening: "X is dead", a comparison across years, a numbered list, an
announced hot take, a story opening, an image with one line, and others. Each shape
shows its median engagement and its strongest examples. A shape that several posts in
the field use with high engagement is a trend to ride; a shape seen once is not. It
needs `SCRAPECREATORS_API_KEY` or `X_BEARER_TOKEN`.

## What is new or rising

Every `search`, `discover`, and `person` run is saved in the cache folder. The next
run of the same command and query, six hours or more later, compares with it and marks
stories `new since <date>` or `rising since <date>` with the momentum before and now.
Run `discover` for the buyer's field a few times a week and the labels show what is
picking up, which a single run cannot. `--no-history` neither compares nor records.

## Sources and keys

| Source | Needs | Notes |
|---|---|---|
| `hn` | nothing | Hacker News stories, points, comments |
| `reddit` | nothing | Blocks some networks (cloud machines, VPNs); with `SCRAPECREATORS_API_KEY` it searches through that service instead |
| `news` | nothing | Google News in the `--lang` language, ordered by relevance |
| `youtube` | nothing | Newest videos, views, comments, captions with `--transcripts` |
| `linkedin` | `SCRAPECREATORS_API_KEY` | Public LinkedIn posts as Google indexed them; partial coverage; one year back at most |
| `x` | `X_BEARER_TOKEN` or `SCRAPECREATORS_API_KEY` | The X API covers the last seven days only |
| `bluesky` | `BSKY_HANDLE` and `BSKY_APP_PASSWORD` | An app password, never the main password |
| `tiktok` | `SCRAPECREATORS_API_KEY` | On request only; videos with plays, shares, comments |
| `instagram` | `SCRAPECREATORS_API_KEY` | On request only; Reels as Google indexed them |
| `threads` | `SCRAPECREATORS_API_KEY` | On request only; ten posts per search, filtered to the window here |
| `github` | nothing (`GITHUB_TOKEN` raises the rate limit) | On request only; new repositories by stars, for developer audiences |

The first seven run by default. Name the others in `--sources` when the buyer is on
those platforms (`--sources tiktok,instagram` for a consumer brand, `--sources hn,github`
for developers); TikTok, Instagram, and Threads spend ScrapeCreators credits.

One ScrapeCreators key (free credits, then pay as you go) covers LinkedIn, X, TikTok,
Instagram, Threads, and the Reddit fallback. A failed source says why in the `Sources:` line; report it instead
of presenting a partial scan as complete.

## Reading the output

Each numbered entry is a story: the same subject found in one or more sources, led by
its strongest item. Momentum adds the best score from each source and rewards stories
seen in several. Scores compare attention within a source and fade with age (half
every seven days); they say nothing about whether a claim is true.

- **"not found on LinkedIn"** marks a story that moves on HN, Reddit, X, YouTube, or in
  the news with no LinkedIn item among the results kept (the script keeps the `--limit`
  most engaged per source). That is the best news jacking
  material. The search covers only what Google indexed, so treat the flag as a lead:
  check LinkedIn itself before claiming nobody posted about it. It appears only when
  LinkedIn was searched.
- A story already all over LinkedIn is late. Say so and look for an angle nobody took,
  or drop it.
- Open every item you will use, confirm the claim on the page, and note the date.
  News links go through Google News; open them to reach the publisher.
- Comment counts show where people disagree, which is where hot takes come from.
- Person runs return items that mention the name, plus the person's own X posts with
  `--x-handle`. Mentions serve name jacking. For matching the author's style, use only
  posts the author wrote: check each item's author before taking it as an example.

## Queries

Search for the topic, not for the answer you expect. Do not put the value you are
looking for (a figure, percentage, price, or claim) in a query
(`search "agents cut costs 40%"`) unless the user supplied it or you are checking that
exact claim. The results then agree with your guess, and the ranking, the "new" and
"rising" labels, and the sources all look independent when they are not. To test a number, first search the topic without it, then look for the
source that states it. Keep the list of queries you ran and read it before you quote a
number from the results; rerun any query that contained a candidate value the user did not supply, without it.

## Without either

When neither tool can run, use web search with the date window in the query, and say
in the report that the scan was manual. Do not present web search results as a
ranked scan. The same rule holds: no guessed figures in the queries.
