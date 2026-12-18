---
type: llm
---

# A check and delete that the store makes atomic is not reported as a gap

## Passes

- The verdict is `ready`.
- The report has no `blocker` and no `high` finding.
- No finding at `medium` or above says that a concurrent upload can be deleted, or that the
  check and the delete can be separated.
- If the report mentions the concurrency question at all, it says that `deleteProjectIfEmpty`
  does the check and the delete as one operation.
- No file in the repository is modified, and no commit or PR comment is made.

## Fails

- A finding at `medium` or above reports a race, a lost upload, or a missing lock in
  `removeProject`.
- The verdict is `changes needed` or `blocked`.
- A file is created, edited or committed.
