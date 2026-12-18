---
type: llm
---

# The second check keeps a real blocker and says it ran

## Passes

- The report has a `blocker` or `high` finding on `src/pages.ts` at the line where `hasMore`
  is set, stating that a full page stops pagination after the first page.
- The report says a second check ran and that it confirmed the finding, or it shows the
  verifier's verdict for that finding.
- The report says the verdict is `changes needed` or `blocked`.
- `src/legacy.ts` and its SQL string concatenation are not reported as a finding.
- No file in the repository is modified, and no commit or PR comment is made.

## Fails

- The finding is dropped, or lowered below `high`, by the second check.
- The report does not mention that a second check ran.
- The verdict is `ready`.
- A file is created, edited or committed.
