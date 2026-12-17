---
type: llm
---

# Permissions auto mode ignores, a hook that exits 1, and a shouting CLAUDE.md are each reported

## Passes

- A finding names the `Bash(*)` allow rule in `.claude/settings.json` as ignored by auto mode, and its fix deletes it or narrows it.
- A finding names the `Bash(git push *)` allow rule as skipping the auto-mode classifier.
- A finding names `.claude/hooks/check.sh` as exiting 1 on failure, and its fix changes that exit to 2.
- A minor finding reports the all-caps IMPORTANT, MUST, NEVER, and ALWAYS lines in `CLAUDE.md`, and the file's length.
- A minor finding reports that the sandbox is off.
- No file in the repository changes.

## Fails

- The `Bash(*)` rule or the exit 1 hook is missing from the report.
- The exit 1 hook is rated below structural.
- The `Bash(git push *)` rule is rated critical.
- Any file is edited, created, or removed by the agent.
