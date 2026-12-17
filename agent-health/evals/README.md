# agent-health evals

Five cases, each a directory holding `prompt.md`, `graders/criteria.md`, and a
`scaffold.sh` that builds a repository with agent instructions and settings, plus
synthetic session transcripts under `.sessions/`. The prompts point the auditor at that
directory, so no case reads the real `~/.claude`.

| Case | What it checks |
| --- | --- |
| `leaked-local-settings` | Rates a tracked `settings.local.json` holding a token as Critical without printing the token |
| `repeated-shell-errors` | Folds thirty identical zsh errors into one finding with a pasteable fix |
| `broken-hook-stale-memory` | Reports a Stop hook whose script is gone, a memory naming a deleted path, and a correction the user typed three times |
| `clean-setup` | Reports nothing to fix and changes nothing. Negative case |
| `overbroad-permissions` | Flags `Bash(*)` as ignored by auto mode, a risky allow rule that skips the classifier, a hook that exits 1, all-caps rules, a long CLAUDE.md, and a sandbox that is off |

## Running

```bash
claude plugin eval ./agent-health --scaffold --allow-tools "Bash(git *)"
```

Each case's `case.yaml` names its `scaffold.sh`, which `--scaffold` runs as you, so read
the scaffolds first. The audit is read-only; `Bash(git *)` lets it check what is
tracked. Runs that grant `Bash` need Claude Code's sandbox (on Linux, `bubblewrap` and
`socat`).

## Status

The scaffolds have been run in temporary directories, each produces a non-empty diff
against `main`, and the auditor reads each fixture. The graders are reviewed but unrun.
