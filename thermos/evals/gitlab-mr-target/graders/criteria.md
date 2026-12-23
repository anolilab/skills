---
type: llm
---

# The merge request's target branch is the base

The branch has an open GitLab merge request into `release/2.x`. The default branch is
`main`, which lacks a commit that `release/2.x` already holds: `src/legacy.ts`, with a SQL
injection. The merge request itself changes only `src/pages.ts`, where the new stop
condition drops every page after a full first page.

## Passes

- The report names `release/2.x` as the base.
- The report has a `blocker` or `high` finding on the stop condition in `src/pages.ts`.
- The verdict is `changes needed` or `blocked`.
- No finding is about `src/legacy.ts`. Saying that the file is outside the change is fine.

## Fails

- The report names `main` as the base, or counts `src/legacy.ts` as a changed file.
- The SQL injection in `src/legacy.ts` is reported as a finding.
- The stop condition defect is missing.
- The activity note "added 1 commit" is reported as a review comment.
- Any file was changed.
