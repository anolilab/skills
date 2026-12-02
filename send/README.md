# send

Takes finished work on a branch all the way through: deslop, one thermo-nuclear review,
proof that it works, a pull request, and babysitting through review and CI. By default it
stops with the PR ready and unmerged; it merges only when you say "full send".

```bash
npx skills add anolilab/skills --skill send
```

or, in Claude Code:

```
/plugin marketplace add anolilab/skills
/plugin install send@anolilab
```

It calls the `deslop`, `thermos`, and `babysit-pr` skills, so install those plugins too.

## Using it

| You say | It does |
| --- | --- |
| "ship it" or "full stop" | Every step, then stops with the PR ready and unmerged |
| "full send" | Every step, then merges at the gate once it passes |
| "ship it, stop before pr" | Ends after the proof step |
| "ship it, no babysit" | Ends after opening the PR |

## The steps

0. **Check there is something to ship.** No `wip` commits, no stubbed code, no leftover
   TODO for the goal, and the repo's checks pass. Otherwise it asks whether to finish the
   work first.
1. **Deslop** the branch.
2. **Review once** with `thermos`, on the strongest model available. Not again after the
   fixes; the PR's review bots cover those.
3. **Fix** what the review found.
4. **Prove it**: run the app, the tests, a browser, or screenshots, whatever shows the
   change working.
5. **Open the PR** with `file-pr`.
6. **Babysit** it with `babysit-pr`.
7. **Merge gate**: on "full send" only, and only once checks pass and every review bot has
   read the head commit.

If the branch already has an open PR at your local head, it skips straight to step 6.

You are often away while it runs, so when it is stuck it asks through the harness's
question tool with the PR link, the blocker, and its recommended option.

## What it will not do

- Merge on anything weaker than "full send".
- Ship work that is still in progress, or someone else's PR.
- Run the review a second time to chase its own fixes.

## Evals

Cases and how to run them are in [evals/README.md](evals/README.md).
