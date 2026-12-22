# Research

## What already answers the question

Search the reader's question as they would type it, in the article's language. Read
the top results and, where available, what AI answers say. For each, note:

- the answer it gives and how fast it gives it;
- what it gets wrong, leaves out, or hedges;
- whether it shows first-hand experience or only summarizes.

The gaps are the article's reason to exist. Write them into the brief.

## Sources

Prefer, in this order:

1. Primary sources: official documentation, pricing pages, release notes, laws and
   regulators, original studies with their method.
2. Reputable secondary sources that cite primary ones.
3. Practitioner reports (engineering blogs, conference talks) for experience, clearly
   framed as one team's experience.

Vendor blogs and listicles are leads to find the primary source, not sources
themselves. A statistic without a traceable origin does not go in.

## Verify before citing

Open every page you will cite and confirm the exact claim is on it, with the number
and its context. Record the date you checked. If two sources disagree, say so in the
article or pick the primary one and say why. If you cannot open a source, do not cite
it.

## Search queries

Search with the reader's question and the subject's own terms, never with a guessed
answer. Do not put the value you are looking for (a price, percentage, rate, count,
ranking) in a query unless the author gave it or you are checking that exact claim
against a source. Names, product versions, and date windows are fine; they scope the
search without answering it. `therapist rate "$250" OR "$300"` returns pages that
already say $250 or $300, so every later step (citations, averages, percentiles) runs
on a sample your guess selected. It looks sound because the links are real and the
arithmetic is correct.

- For a number you must find, search for the kind of source that publishes it: the
  regulator, the survey, the dataset, the pricing page, with the method's words
  ("wage survey", "95th percentile").
- For a spread or a tail (percentile, range, typical versus top), find the dataset and
  compute from it. Do not collect quotes that mention numbers. When the primary source
  publishes only the aggregate, cite that figure with its method, source, and the date
  you checked it, and do not call it computed.
- If a number comes to mind before you search, note it as a hypothesis and keep it out
  of the queries. When a result contradicts it, the result wins.
- Keep the list of every query you ran in the research notes. Before a number goes in
  the draft, read the list: if any query contained a candidate value that the author did
  not supply, rerun it without the value and use that result. A query that checks an
  author-supplied value is exempt.
- More searches per question do not dilute this; each query can bias the sample.
- When you hand research to a subagent or another tool, put this rule in its brief. You
  cannot see the queries it writes, so ask it to return them with its findings.

## Things that change

Prices, plan names, free tiers, limits, API versions, legal deadlines, and commission
rates go stale. Either state them with the month and year checked ("as listed on the
pricing page in March 2026"), or describe the shape ("billed per seat, with a free tier")
and link to the source. Never copy them from another article.

## Information gain

Before drafting, write one sentence: "This article adds ___ that the top results do
not." Valid answers: the author's own measurement, a worked example from a real
project (with the author's input), screenshots or a recording of the author using
the tools, a method for choosing, a clear verdict with reasons, a comparison along
criteria the others skip. "A better summary" is not one.

Note how the AI answers for the question describe each option ("best for", price,
specialty). Where they are wrong or vague, the article's verdicts and table are the
place to state it plainly, with a source.
