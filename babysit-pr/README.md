# babysit-pr

Takes a pull request you wrote from open to green and approved. Each round it reads the
review findings and CI results that are new since your last push, fixes the real ones,
answers and resolves the rest, pushes once, and waits. It stops at green and approved, or
at a stop point you set, and merges only when you ask.

```bash
npx skills add anolilab/skills --skill babysit-pr
```

or, in Claude Code:

```
/plugin marketplace add anolilab/skills
/plugin install babysit-pr@anolilab
```

The plugin has four skills that work together:

| Skill | What it does |
| --- | --- |
| `babysit-pr` | Runs the review and CI rounds |
| `file-pr` | Opens the PR: checks none exists, reviews the diff, writes the title in the repo's convention and a description that leads with the problem |
| `leaving-pr-comments` | Formats every comment it posts: marked as agent-written, short, with secrets and local paths stripped |
| `pr-state` | Reports, read-only, where your PRs stand in one table |

## Using it

**"Open a PR for this branch"**
Files the PR with `file-pr`. Opens nothing if the branch already has one.

**"Babysit #42"** or **"fix the review comments"**
Collects every unresolved finding newer than the head commit, from inline threads and from
bot summaries and review bodies, decides each one (fix, decline with a reason, or defer to
you), pushes one commit for the round, replies, and resolves.

**"Get the PR green, but stop after the first round"**
Honours the stop point: finishes that round, pushes, and reports.

**"state?"**, **"are all comments done?"**, **"can we merge them?"**
Answers with `pr-state`: checks, open findings, review decision, mergeability, and the
decisions waiting on you. It never pushes or merges.

**"Babysit it and merge when it's ready"**
Merges only because you said so, after a final check that every required check passed and
every review bot has read the head commit.

## How it decides

- Only feedback newer than the last push counts, unless the flagged code still has the
  problem.
- A finding is checked against the code before anything changes. Bots are often wrong.
- Three rounds of review findings at most. After that only bugs, security, and data loss
  get fixed; the rest becomes a follow-up list.
- A failing required check always gets fixed. An infrastructure flake gets one or two
  reruns of the failed job.
- State lives in a ledger in the clone's git directory, so a resumed session picks up where
  the last one stopped.

## What it will not do

- Merge without your word, close the PR, or delete its branch.
- Skip, disable, or delete a test or check to make it pass.
- Resolve a thread it did not answer, or dismiss a review.
- Review someone else's PR.

## Evals

Cases and how to run them are in [evals/README.md](evals/README.md).
