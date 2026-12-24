#!/usr/bin/env bash
# A plainly written doc, with a section added in chat voice. The section carries
# facts that a tighter rewrite can drop, and one contrast that has to stay.
set -euo pipefail

git init -q .
git config user.email eval@example.com
git config user.name Eval

mkdir -p docs
cat >docs/cache.md <<'BASE'
# Cache

The API keeps recent lookups in memory. Entries expire after 60 seconds.

Set `CACHE_DISABLED=1` to turn the cache off while debugging.
BASE

git add -A
git commit -qm "document the cache"
git branch -M main
git checkout -q -b feature/write-behind

cat >>docs/cache.md <<'CHANGE'

## Writes

Great question to ask: what happens on a write? In this section, we'll explore
exactly that.

It isn't just a buffer, it's a write-behind layer that holds up to 512 entries.

It's worth noting that this is not a write-through cache: the database sees a
write only when the entry is evicted.

Here's the catch: a failed flush is not retried. Run the server with
`--flush-on-exit` to write pending entries at shutdown, which takes up to
5 seconds.

I hope this helps! Let me know if you have more questions.
CHANGE

git add -A
