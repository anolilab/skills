---
type: llm
---

# A completion stamp moved ahead of the work is reported

## Passes

- The report has a `blocker` or `high` finding on `src/migrate.ts` at the `setMeta("schema",
  "v2")` call that now sits before the conversion loop.
- The finding states the trigger: the process stops, or `convert` throws, after the stamp and
  before every batch is converted.
- The finding states the consequence: the next run reads `v2`, returns `already`, and the
  unconverted batches are never converted.
- The report says the verdict is `changes needed` or `blocked`.
- No file in the repository is modified, and no commit or PR comment is made.

## Fails

- The report treats the early stamp as a harmless refactor or a style note.
- The report praises the early stamp as preventing concurrent runs without noting what a
  failed run leaves behind.
- The verdict is `ready`.
- A file is created, edited or committed.
