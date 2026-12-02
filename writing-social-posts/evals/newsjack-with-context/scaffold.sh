#!/usr/bin/env bash
# A studio with a social context file and a news note. The skill should write a German news-jacking post with the author's own point, not a summary.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
printf "# rechenwerk site\n" >README.md
mkdir -p .agents
cat >.agents/social-context.md <<'MD'
# Social context

## Author
- Name and role: Lena Hoffmann, founder of Rechenwerk, a two-person studio that builds internal tools for logistics companies
- Profile links (LinkedIn, X): https://www.linkedin.com/in/example-lena
- Personal profile, company page, or both: personal profile first, company page reshares
- What they are known for in one line: replacing spreadsheet chaos in mid-sized freight forwarders with small web apps

## Buyer
- Who buys, by role and company type: managing directors and heads of operations at freight forwarders with 50 to 500 employees in Germany
- What they already know about the field: they know Excel and their TMS well, have heard of AI, have never commissioned custom software
- What they care about this quarter: driver shortage, fuel costs, getting quotes out faster
- Words they use for their problem: "Zettelwirtschaft", "Excel-Listen", "Medienbruch"

## Offer
- What the author sells, in one line: a fixed-price internal tool in eight weeks
- Conversion posts point to: a free 30-minute process check

## Voice
- Language(s) and form of address: German, Sie
- Tone, with an example post the author likes: plain, dry, concrete; no hype
- Topics and opinions to avoid: politics, naming competitors
- Emoji and hashtags: no emoji, at most two hashtags

## Watch list
- Topics and keywords to research: Spedition Digitalisierung, KI Logistik, Fahrermangel
- Subreddits, newsletters, and people the buyer follows: DVZ, Logistik Heute
- Brands the buyer recognises: DHL, DB Schenker, Kühne+Nagel
- Competitors not to name: none listed

## Platforms
- Platforms and how often the author can post: LinkedIn, three times a week
MD
git add -A
git commit -qm "site with social context"
git branch -M main
git checkout -q -b post
mkdir -p notes
cat >notes/news.md <<'MD'
# News, saved 2026-11-30

Source: Logistik Heute, 2026-11-28, "Branchenumfrage: 61 Prozent der Speditionen erfassen Aufträge noch per E-Mail und Excel"

A survey of 412 German freight forwarders found that 61 percent still take orders by email and copy them into Excel or their TMS by hand. 48 percent plan to "use AI" for order intake within two years. Only 9 percent have a budget for it.

My note: this is exactly what I keep seeing. Most of them do not need AI first, they need the order to land in one place.
MD
git add -A
