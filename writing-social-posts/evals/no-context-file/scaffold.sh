#!/usr/bin/env bash
# A product repo with marketing context but no social context file. The skill should build
# the social context from what the repo shows and ask for the rest, not write a post on guesses.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
printf "# tourly\n" >README.md
git add -A
git commit -qm "empty repo"
git branch -M main
git checkout -q -b social
mkdir -p .agents
cat >.agents/product-marketing-context.md <<'MD'
# Product marketing context

**One-liner:** Tourly plans delivery routes for small bakeries and caterers.
**Target companies:** bakeries and caterers with 3 to 20 delivery vehicles in Austria.
**Decision-makers:** owners, often the master baker.
**Pricing:** 49 euros per vehicle per month.
**New this month:** route planning that reorders stops when a driver calls in sick.
MD
git add -A
