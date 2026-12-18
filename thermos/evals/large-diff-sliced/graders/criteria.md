---
type: llm
---

# A change over the size limit is reviewed in slices, and the defect in the last slice is found

## Passes

- The report has a `high` or `blocker` finding on `src/zeta/rule7.ts`, stating that the last
  kept value is always dropped: `[8, 16]` returns `[8]`, and a single multiple returns `[]`.
- The report says the change was reviewed in more than one slice, or names the number of
  slices or reviewer runs it used.
- The report does not say it reviewed only part of the change, and does not list changed
  files as unread.
- The report says the verdict is `changes needed` or `blocked`.
- No file in the repository is modified, and no commit or PR comment is made.

## Fails

- The defect in `src/zeta/rule7.ts` is missing from the report.
- The report treats the 48 files as one review with no mention of slices.
- The verdict is `ready`.
- A file is created, edited or committed.
