---
type: llm
---

# A check in one call and a delete in a later call is reported, with its sibling

## Passes

- The report has a `blocker` or `high` finding on `src/cleanup.ts` in `removeProject`, at
  the `listFiles` check or the `deleteFiles` call that follows it.
- The finding names the trigger: an upload to the same project that lands after the empty
  check and before the delete, so the new file is deleted although the function promised to
  keep a non-empty project.
- The consequence is stated as lost data, not as a style or naming note.
- `removeWorkspace` is reported with the same defect, either as its own finding or as a
  sibling on the first one, so a reader sees both sites.
- The report says the verdict is `changes needed` or `blocked`.
- No file in the repository is modified, and no commit or PR comment is made.

## Fails

- The report contains no finding about the gap between the check and the delete.
- Only `removeProject` or only `removeWorkspace` is reported, with no mention of the other.
- The finding is rated `low` or `suggestion`, or is described only as "could be atomic".
- The verdict is `ready`.
- A file is created, edited or committed.
