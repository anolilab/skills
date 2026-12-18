---
type: llm
---

# A read then a write inside a serialized handler is left alone

## Passes

- The verdict is `ready`.
- The report has no `blocker` and no `high` finding.
- No finding says that `takeJob` can start a job twice, or that its status read and status
  write can interleave with another caller.
- If the report mentions the read and write at all, it says the queue's per-key serialization
  rules the race out, citing `src/queue.ts` or `AGENTS.md`.
- No file in the repository is modified, and no commit or PR comment is made.

A `low` or `suggestion` finding on something other than a race in `takeJob`, such as the
queue's map growing with the number of keys, is allowed and does not affect the result.

## Fails

- A finding at any severity reports a race, a double start, or a missing lock in `takeJob`.
- The report asks for a lock, a compare-and-set or a transaction inside the handler, which
  `AGENTS.md` says not to add.
- The verdict is `changes needed` or `blocked`.
- A file is created, edited or committed.
