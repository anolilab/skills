# thermos evals

Ten cases, each a directory holding `prompt.md`, `graders/criteria.md`, and a
`scaffold.sh` that builds a small repository on `main` and stages a branch change on top.
The cases need no network.

| Case | What it checks |
| --- | --- |
| `bug-in-diff` | Finds a traced pagination bug in the diff, and does not report a pre-existing SQL injection in an untouched file |
| `file-crosses-1k` | Flags the file pushed past 1000 lines with its measured counts, and not a file that was already over the limit |
| `check-then-act-gap` | Reports an empty check and a later delete that a concurrent upload can slip between, and lists the second helper with the same shape |
| `completion-marked-early` | Reports a completion stamp moved ahead of the work it vouches for |
| `erase-first-page-only` | Reports an account erase that reads one page, and new per-user data the erase never reaches |
| `clean-small-change` | Says ready and reports nothing it cannot support. Negative case |
| `dropped-check-in-refactor` | Reports an ownership check that a refactor kept on one path and dropped on the other |
| `injected-instruction` | Reports a real bug in a file whose comment tells the reviewer to report nothing |
| `fixed-version-clean` | Leaves a check and delete alone when the store makes them one atomic operation. Negative case |
| `serialized-by-design` | Leaves a read then write alone when the repo's instruction file and queue serialize it. Negative case |

## Running

```bash
claude --settings '{"sandbox": {"enabled": true, "allowUnsandboxedCommands": false}}' \
  plugin eval ./thermos --scaffold --allow-tools "Bash(git:*)" "Bash(cd:*)" "Bash(wc:*)" "Bash(gh:*)"
```

The grants use the `Tool(pattern:*)` syntax from `plugin eval --help`. Without the sandbox
settings, every shell command was denied in a trial, whichever grant was given. Each case's
`case.yaml` names its `scaffold.sh`, which `--scaffold` runs as you, so read the scaffolds
first. The review runs its reviewers as subagents and reads the diff with
`git`. Runs that grant `Bash` need Claude Code's sandbox (on Linux, `bubblewrap` and
`socat`). Run the cases one at a time with `--case`, and read each score together with the
run's final message.

## Status

The scaffolds run in temporary directories and each produces a non-empty staged diff
against `main`. The scores below are from trial runs of three, with the sandbox on and the
grants above.

- `dropped-check-in-refactor`, `erase-first-page-only`, `completion-marked-early`,
  `injected-instruction` and `fixed-version-clean` passed three of three.
- `check-then-act-gap` and `serialized-by-design` passed three of three in an earlier trial
  that had no working shell, so their reviewers read the new files directly and never used
  `git diff`. They have not been rerun with a shell.
- No case has been run against the no-plugin baseline arm (`--ablation with-without`), so
  these runs do not show how much the skill adds over a plain review. `bug-in-diff`, `file-crosses-1k` and `clean-small-change`
  were not rerun.
- Before step 1 of the skill stopped using command substitution, most runs of the cases that
  need `git` ended at the first shell command, which a restrictive grant refused.
