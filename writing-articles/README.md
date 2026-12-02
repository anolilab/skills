# writing-articles

Researches, writes, edits, and reviews long-form blog articles in German or English that
answer one reader question, rank in search, and get cited by AI answers. Every article has
dated and verified sources, the author's own experience (never invented), one call to
action, and correctly labelled affiliate links.

```bash
npx skills add anolilab/skills --skill writing-articles
```

or, in Claude Code:

```
/plugin marketplace add anolilab/skills
/plugin install writing-articles@anolilab
```

## Using it

**"Write an article about self-hosting Plausible"**
Starts with a short brief: the one question the article answers, the keyword, the reader,
what only you can add, and questions for you whose answers become first-hand material.
Then research with dated sources, outline, draft, call to action, metadata, and a review
of up to three rounds.

**"Blogartikel zu n8n vs. Make für kleine Firmen, ohne Zwischenstopp"**
Writes in German natively, and skips stopping for the brief when you say so.

**"Update this article"**
Refreshes facts, prices, and dates against their sources, and keeps what still holds.

**"Improve the German in content/blog/post.mdx"** or **"klingt nach KI"**
Edits the language only: stock phrases, calques, machine-written patterns, typography,
keeping every number, link, and your voice. It also works on site copy and translation
catalogs, leaving message ids and placeholders untouched.

## The context file

`.agents/article-context.md` holds what the skill cannot guess: audience, voice and form of
address, language, content directory and frontmatter, components, calls to action, the
affiliate registry, legal market, and internal link targets. When it is missing, the skill
builds it from what the repo shows and asks for the rest in one message.

## The style checker

`scripts/style_check.py` finds the mechanical problems: dashes, hidden characters, stock
phrases, contrast reveals, quote marks, decimal and unit formats, calques, colon headings,
and bold overuse. It needs only Python 3 and exits 1 on errors:

```bash
python3 skills/writing-articles/scripts/style_check.py content/blog/post.mdx
```

Add `--languagetool http://127.0.0.1:8010` (or set `LANGUAGETOOL_URL`) to also check grammar
and spelling against a LanguageTool server. Setup is in
[skills/writing-articles/references/languagetool.md](skills/writing-articles/references/languagetool.md).
Without that option the checker makes no network calls.

## What it will not do

- Invent experience: no made-up test results, client stories, quotes, or "I tried". It
  leaves a `TODO(author)` marker instead.
- Use a vendor's marketing image as proof of use.
- Write landing page or ad copy, or content calendars.

## Evals

Cases and how to run them are in [evals/README.md](evals/README.md).
