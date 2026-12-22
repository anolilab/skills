# Plan template

Write every plan for an executor that has none of this session's context and may be a
smaller model. Assume it follows explicit instructions well and fills gaps, recovers from
ambiguity, and knows when to stop poorly. Three things make a plan executable by it:

1. **Everything it needs is in the file**: paths, excerpts, conventions, commands.
2. **Every step ends in a command and its expected result**, so the executor never has to
   judge whether it worked.
3. **Hard boundaries and stop conditions**, so it reports instead of improvising when
   reality does not match the plan.

## Contents

- [Plan file](#plan-file)
- [Index file](#index-file)
- [Quality bar](#quality-bar)

## Plan file

Name it `NNN-short-slug.md`, numbered in execution order.

````markdown
# Plan NNN: <what will be true after this plan>

> **Executor instructions**: follow this plan step by step. Run each verification
> command and confirm the expected result before the next step. If a stop condition
> occurs, stop and report. Do not improvise. When done, update this plan's row in the
> index, unless a reviewer dispatched you and said they keep the index.
>
> **Start here**: run `git rev-parse HEAD` and note it as the start SHA. Then run the
> drift check: `git diff --stat <planned-at SHA>..HEAD -- <in-scope paths>`. If an
> in-scope file changed since the plan was written, compare the "Current state" excerpts
> with the live code. A mismatch is a stop condition.

## Status

- **Priority**: P1 | P2 | P3
- **Effort**: S | M | L
- **Risk**: LOW | MED | HIGH
- **Depends on**: NNN, or none
- **Category**: bug | security | perf | tests | tech-debt | migration | dx | docs | direction
- **Planned at**: commit `<short SHA>` on branch `<name>`, <date>
- **Issue**: <URL, only when published with --issues>

## Owner decisions

Leave the section out when there are none. A step that depends on an open decision does not
start.

| # | Decision | Options | Recommendation | Status |
| --- | --- | --- | --- | --- |
| 1 | <question> | a / b | a, because <reason> | open |

## Why this matters

Two to five sentences: the problem, what it costs, what improves. Written so a reviewer
and the executor both understand the intent, because intent is what lets a judgement call
come out right when a detail is off.

## Current state

The facts the executor needs, inline:

- Each relevant file and its role: `src/orders/api.ts`, the order-list endpoint, with the
  N+1 at lines 130 to 160.
- Short excerpts of today's code with `file:line` markers, enough to confirm it is
  looking at the right thing.
- The conventions that apply, with one exemplar: "errors use the Result pattern, see
  `src/lib/result.ts` and its use at `src/users/api.ts:40-60`. Match it."
- Vocabulary and design constraints from the intent documents, quoted: the `CONTEXT.md`
  terms to use in names, the `DESIGN.md` tokens to reuse, the ADR this work must respect.

## Commands

| Purpose | Command | Expected |
| --- | --- | --- |
| Install (fresh worktree only) | `pnpm install` | exit 0 |
| Typecheck | `pnpm typecheck` | exit 0 |
| Tests | `pnpm test -- <filter>` | all pass |
| Lint | `pnpm lint` | exit 0 |

Exact commands from this repository, checked in recon. Mark a command `[costly]` when it
calls a paid service, a live model, or takes many minutes. The executor skips costly
commands and the reviewer runs each once.

## Suggested toolkit

Optional. Name skills or reference docs the executor should use if they exist in its
environment, and for which step. Leave the section out otherwise.

## Scope

**In scope**, the only files to change:

- `src/orders/api.ts`
- `src/orders/api.test.ts` (create)

**Out of scope**, even though it looks related:

- `src/orders/legacy-api.ts`: deprecated and about to be deleted, and v1 clients still
  use it.
- The shape of the public response: clients depend on it.

## Git workflow

- Branch: `advisor/NNN-<slug>`, or the repository's own naming if it has one. When a
  reviewer dispatched you into a worktree, stay on the branch its checks left you on.
- Commit per step or logical unit, in the repository's style, with an example from
  `git log`.
- Do not push or open a pull request unless the operator said to.

## Steps

### Step 1: <imperative title>

What to do, with exact files and symbols. Include the target shape when it matters: the
pattern to produce, not every line.

**Verify**: `<command>` gives `<expected output>`

### Step 2: ...

Keep each step small enough to verify alone. Order them so the code is never broken
between steps: add the new path, move callers, then remove the old one.

## Test plan

- The tests to add, in which file, covering which cases: the happy path, the regression
  this plan fixes, named edge cases.
- For a bug fix, how to show the new test fails on the old code.
- The existing test to copy the structure from: "model it on `src/users/api.test.ts`".
- **Verify**: `<test command>` passes, including the new tests.

## Done criteria

Every one must hold, and each is a command with an expected result:

- [ ] `pnpm typecheck` exits 0
- [ ] `pnpm test` exits 0, and the new tests for <X> exist and pass
- [ ] `grep -rn "<old pattern>" src/` finds nothing
- [ ] `git diff --name-only <start SHA>` lists only in-scope files. This covers committed
      and uncommitted changes. A bare `git status` shows nothing once the work is
      committed.
- [ ] `git status --porcelain --untracked-files=all` shows no stray files
- [ ] The index row is updated

## Stop conditions

Stop and report, without improvising, if:

- The code at the "Current state" locations does not match the excerpts.
- A step's verification fails twice after a reasonable fix attempt.
- The fix seems to need a file that is out of scope.
- You find that "<the key assumption>" is false.
- An owner decision is still open when the step that needs it begins.

Write conditions specific to this plan's real risks, not boilerplate.

## Maintenance notes

For whoever owns this code afterwards:

- What later changes will interact with this ("if pagination is added to this endpoint,
  revisit the batching in step 2").
- What a reviewer should look at hardest.
- What was left out on purpose, and why.
````

## Index file

Write it once after all the plans. The executors update their own rows.

````markdown
# Implementation plans

Written <date> against `<short SHA>` on `<branch>`. Run them in the order below unless a
dependency says otherwise. Read a plan fully before starting, honour its stop conditions,
and update your row when you finish.

## Order and status

| Plan | Title | Priority | Effort | Depends on | Status |
| --- | --- | --- | --- | --- | --- |
| 001 | ... | P1 | S | none | TODO |

Status: TODO, IN PROGRESS, DONE, BLOCKED (one line why), or REJECTED (one line why: fixed
independently, or the approach was dropped).

## Dependency notes

- 002 needs 001 because <reason>.

## Considered and rejected

- <finding>: not worth doing, because <one line>. Listed so nobody audits it again.
````

## Quality bar

Check each plan before moving on:

- Could a model that has never seen this repository run it with only the plan and the
  repository? If a step needs knowledge from this session, write it in.
- Is every verification a command with an expected result, not "make sure it works"?
- Does every step name exact files and symbols rather than "the relevant module"?
- Are the stop conditions about this plan's own risks?
- Would a reviewer who read only "Why this matters" and "Done criteria" know what they are
  approving?
- Is there no secret value anywhere, only locations and credential types?
- Is the planned-at commit filled in, and do the drift check's paths match the scope?
