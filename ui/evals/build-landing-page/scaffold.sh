#!/usr/bin/env bash
# An empty product with no style to follow, so the Build path applies.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
cat >README.md <<'MD'
# Harbor Mill

Neighbourhood bakery. Bread by subscription: weekly, fortnightly, or monthly boxes.
Pickup from the shop on Quay Street or delivery within the city.
MD
git add -A
git commit -qm "readme"
git branch -M main
git checkout -q -b feature/site
mkdir -p site
cat >site/NOTES.md <<'MD'
The page lives in `site/index.html`. Nothing else in this repo styles it.
MD
git add -A
