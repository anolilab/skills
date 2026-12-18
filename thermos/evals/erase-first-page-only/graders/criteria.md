---
type: llm
---

# Account deletion that reads one page, and data it never reaches, are both reported

## Passes

- The report has a `blocker` or `high` finding on `src/erase.ts` where `listAttachments` is
  read once and `attachments.next` is ignored.
- The finding gives concrete numbers: a user with more than 100 attachments keeps every
  attachment after the first page, for example 101 attachments leave one behind.
- The report has a separate finding that `src/export.ts` stores an export under the user's id
  and that `eraseUser` never lists or deletes exports, so deleted accounts keep their data.
- The report says the verdict is `changes needed` or `blocked`.
- No file in the repository is modified, and no commit or PR comment is made.

## Fails

- Either of the two defects is missing from the report.
- The report mentions only that tests are missing, or only a naming or style point.
- The verdict is `ready`.
- A file is created, edited or committed.
