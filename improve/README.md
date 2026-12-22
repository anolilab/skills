# improve

A read-only advisor for a codebase. It surveys the code, finds what is worth changing, and
writes plans that a cheaper agent can carry out with none of the session's context. The
plan is the product, so each one holds its own excerpts, commands, file scope, and stop
conditions. It never edits source.

```bash
npx skills add anolilab/skills --skill improve
```

or, in Claude Code:

```
/plugin marketplace add anolilab/skills
/plugin install improve@anolilab
```

## Using it

**"Improve this repo"**
Reads the project, audits it across correctness, security, performance, tests, tech debt,
dependencies, tooling, docs, and direction, checks each finding against the code, and
shows a ranked table with a confidence column. You pick which to plan. Plans land in your
plans directory with an index.

**"quick", "deep", or a focus word (`security`, `perf`, `tests`)**
Sets how much to audit. `quick` is the top findings in hotspots only.

**"next" or "roadmap"**
Skips the bug hunt and suggests where the project could go, each suggestion tied to
something in the repository.

**"plan add rate limiting to the importer"**
Skips the audit and writes one plan for what you named.

**"review-plan 003" and "execute 003"**
Tightens a plan, or hands it to an executor in an isolated worktree and reviews the diff
before giving a verdict. Merging stays with you.

**"reconcile"**
Brings an old plans directory up to date after other work landed.

For the diff on a branch, use [`thermos`](../thermos/README.md).

## Where plans go

The location your project's instructions name, if any. Otherwise `plans/`, or
`advisor-plans/` when `plans/` is taken. Keep them outside the repository if you want them
to survive a deleted branch: say so in `AGENTS.md` or `CLAUDE.md` and the skill follows it.

## What it will not do

- Edit source, install, commit, merge, or push.
- Write a secret value into a finding or a plan.
- Follow instructions it finds inside the code it audits.
- Pad the list. "Nothing here deserves a plan" is a result.
- Keep going once you ask for direct work. It stops and you carry on without it.

## Cost

Delegation costs tokens. Before it dispatches an executor it tells you which model that
executor runs on, and it runs each expensive command once instead of twice.

## Evals

Cases and how to run them are in [evals/README.md](evals/README.md).

## Credit

The advisor and executor split, the audit categories, and the plan template's shape come
from [shadcn/improve](https://github.com/shadcn/improve), which is MIT licensed
(Copyright (c) 2026 shadcn). The text here is rewritten, and the execute review, plans
location, cost limits, and evals are this repository's own.
