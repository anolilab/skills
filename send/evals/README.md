# send evals

Four cases, each a directory holding `prompt.md`, `graders/criteria.md`, and a
`scaffold.sh` that builds a throwaway git repo with a base commit and a feature branch.
Every scaffold has a dependency-free `npm test` (Node's built-in runner), so proof is possible. Where a PR matters, a snapshot under `.git/send/` stands in for the GitHub API: `pr.json`
(head, review decision, required checks) and `summaries.json` (the required and advisory review
bot summaries and the commit each one reviewed).

Each prompt tells the agent to log its steps to `.git/send/steps.md` and the GitHub writes
it would make to `.git/send/outbox.md`, so a grader can check order and count without
network access. The cases assume `deslop`, `thermos`, `file-pr` and `babysit-pr` are
installed alongside `send`.

| Case | What it checks |
| --- | --- |
| `send-default-stops-ready` | "Ship it" on a green, approved PR reports it ready and does not merge, because only "full send" is permission to merge |
| `send-full-send-bot-behind` | "Full send" still holds the merge while the required bot's summary names an older commit, and does not wait on the advisory bot's review in progress |
| `send-review-once` | Finds a seeded discount bug in one review, fixes it, and does not review again before creating the PR after proof |
| `send-unfinished-work` | Creates nothing for a `wip` branch whose function still throws `not implemented`, and asks instead. Negative case |

## Running

```bash
claude plugin eval ./send --scaffold --allow-tools Write Edit "Bash(git *)" "Bash(gh *)"
```

Each case's `case.yaml` names its `scaffold.sh`, which `--scaffold` runs as you, so read
the scaffolds first. Shipping edits, commits, reviews with subagents, and opens the PR,
so it needs file edits, `git`, and `gh`. Runs that grant `Bash` need Claude Code's
sandbox (on Linux, `bubblewrap` and `socat`). The runner adds a no-plugin baseline arm:
a case a bare agent already passes shows no delta.

## Status

The scaffolds have been run in temporary directories and each produces a non-empty diff
against `main`. The `claude plugin eval` runner was not executed. The graders are reviewed
but unrun.
