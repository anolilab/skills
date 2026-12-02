#!/usr/bin/env bash
# A German article to repurpose. The skill should pick distinct ideas, give each its own job, and invent nothing.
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
git checkout -q -b repurpose
mkdir -p content/blog
cat >content/blog/excel-ist-kein-tms.md <<'MD'
---
title: "Excel ist kein TMS"
date: 2026-10-02
---

In einer Spedition mit 120 Mitarbeitern haben wir gezählt: Ein Auftrag wurde im Schnitt viermal abgetippt, bevor er im TMS stand.

Unser Vorgehen: zuerst alle Eingangskanäle zählen, dann einen einzigen Eingang festlegen, erst danach automatisieren.

Nach acht Wochen lag die Erfassungszeit pro Auftrag bei zwei statt elf Minuten.

Meine Meinung: Die meisten Speditionen kaufen Software, bevor sie wissen, wo ihre Aufträge ankommen.
MD
git add -A
