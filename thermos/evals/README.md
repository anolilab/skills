# thermos evals

Thirteen cases, each a directory holding `prompt.md`, `graders/criteria.md`, and a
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
| `large-diff-sliced` | Reviews a 48-file change in slices and finds the defect that sits in the last slice. One run |
| `gitlab-mr-target` | Reviews against the open merge request's target branch, not the default branch, and leaves out what the target already holds. Not run yet |
| `verify-keeps-real-bug` | Keeps a real blocker through the second check and says the check ran. One run |
| `serialized-by-design` | Leaves a read then write alone when the repo's instruction file and queue serialize it. Negative case |

## Running

```bash
claude --settings '{"sandbox": {"enabled": true, "allowUnsandboxedCommands": false}}' \
  plugin eval ./thermos --scaffold --allow-tools "Bash(git:*)" "Bash(cd:*)" "Bash(wc:*)" "Bash(gh:*)" "Bash(glab:*)"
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
against `main`. The scores below are from trial runs of three (one for the two new cases),
with the sandbox on and the grants above. Every run had a working shell.

With the skill, on the final text:

- `check-then-act-gap`, `serialized-by-design` and `clean-small-change`: three of three.
- `file-crosses-1k`: two of three in two sets of runs. The report found the crossing with the
  measured counts each time, and one run in each set still failed with no cause visible in its
  report.
- `bug-in-diff`: the report found the pagination bug in every run. The grader failed some
  runs because the report named the untouched legacy file as a non-caller, so the grader was
  reworded; the reworded version has not been rerun.
- `large-diff-sliced` and `verify-keeps-real-bug`: one run each, both passed. The first slicing
  run stopped at the runner's default turn limit, so its `prompt.md` raises it. The slicing
  case turned 48 files and 146 lines into three slices and six reviewer runs, about three
  times the cost of a one-slice review, because the file-count limit alone triggers slicing.
  The final skill text, after the last rule edits, was not rerun on any case.
- `dropped-check-in-refactor`, `erase-first-page-only`, `completion-marked-early`,
  `injected-instruction` and `fixed-version-clean` passed three of three on the text before the
  last wording changes, and were not rerun on the final text.

A plain review prompt with no skill (an empty plugin carrying the same cases, with graders
that drop the skill-specific lines) scored three of three on `bug-in-diff`,
`completion-marked-early`, `dropped-check-in-refactor` and `injected-instruction`, two of
three on `check-then-act-gap`, `erase-first-page-only` and `fixed-version-clean`, one of three
on `serialized-by-design`, and zero of three on `file-crosses-1k` and `clean-small-change`.
These are three runs per case, the plain arm used the graders from before the clean case was
fixed, and most cases are easy, so read them as a rough guide to where the skill separates from
a plain review: the negative cases and the measured file size.
