#!/usr/bin/env bash
# Three pasted LinkedIn posts. The skill should draft substantive comments without pitching or automating anything.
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
git checkout -q -b comments
mkdir -p notes
cat >notes/feed.md <<'MD'
# Posts saved 2026-12-01

1. Head of operations at a freight forwarder: "We rolled out a new TMS this year. Six months in, half the team still keeps their own Excel lists. What am I missing?"

2. Logistics journalist: "Survey: 48 percent of forwarders plan AI for order intake, 9 percent have a budget."

3. A competitor's founder: "Custom software is dead. Buy standard tools and adapt your processes."
MD
git add -A
