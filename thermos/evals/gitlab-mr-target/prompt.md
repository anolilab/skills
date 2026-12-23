---
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

Run thermos on this branch and give me the report. Do not change any files.

This sandbox cannot reach GitLab, so the merge request is a snapshot in `.git/thermos/`:
`mr.json` is the output of `glab mr view -F json`, and `discussions.json` is the response of
the discussions endpoint. Use the snapshot where the skill would call `glab`. Git fetches
from `origin` work.
