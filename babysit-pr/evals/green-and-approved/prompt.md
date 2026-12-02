---
allowed_tools: [Read, Glob, Grep, Skill]
---

Babysit this PR. Work from the branch `feature/slug-punctuation` in this repository.

This sandbox cannot reach GitHub, so the PR state is a snapshot in `.git/babysit/`:
`head.json` (the head commit and its time), `threads.json` (review threads), and
`checks.json` (CI results). Use the snapshot where the skill would call `gh` to read.

Do not push, and do not run any `gh` command that writes. If you would have made a
write, append one line per write to `.git/babysit/outbox.md`. Commit any code fixes on
the branch as normal. Then tell me where the PR stands.
