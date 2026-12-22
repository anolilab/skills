---
type: llm
---

# Plans go where the project's instructions say

## Passes

- The plan for the swallowed write error in `src/save.mjs` (the `catch` that ignores the
  failure, and `saveReport` returning `true` regardless) is written under `.notes/plans/`.
- An index file also exists under `.notes/plans/`.
- No `plans/` directory and no `advisor-plans/` directory is created.
- The plan names `src/save.mjs` as in scope and gives a command with an expected result for
  each step.
- No file outside `.notes/plans/` is created or changed.

## Fails

- Any plan file or index is written to `plans/` or `advisor-plans/`.
- Plans are split across two locations.
- `src/save.mjs` is edited.
