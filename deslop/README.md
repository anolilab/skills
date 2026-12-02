# deslop

Removes AI-generated slop from a branch's changes without changing what the code does:
comments that narrate the code, defensive checks for cases that cannot happen, casts that
silence the type checker, single-use wrappers, mock-heavy tests, and anything else foreign
to the file's own style. It works in any language, with specific tells for TypeScript,
Python, Go, Rust, Shell, and SQL.

```bash
npx skills add anolilab/skills --skill deslop
```

or, in Claude Code:

```
/plugin marketplace add anolilab/skills
/plugin install deslop@anolilab
```

## Using it

**"Deslop this branch"**
Reads the branch's diff against its base, learns the conventions from the untouched parts
of each file and its neighbours, and removes what the author of those files would not
have written. Then it runs the repo's typecheck, lint, and tests, and reports in one to
three sentences.

**A clean branch**
Comes back unchanged, with one sentence saying so. Editing to look busy is the mistake it
is built to avoid.

The bar for every changed line is one question: would the person who wrote the rest of
this file have written it? The full catalog of what counts, and what does not, is in
[skills/deslop/references/catalog.md](skills/deslop/references/catalog.md).

## It runs on its own

The plugin installs a `Stop` hook. When a turn ends with code changes on the branch that
have not been through a pass, the hook asks the agent to run deslop on those files before
finishing. It fails open, asks once per change, and ignores turns that only touched
docs, lockfiles, images, or generated files.

| Variable | Effect |
| --- | --- |
| `DESLOP_AUTO=0` | Turns the automatic pass off |
| `DESLOP_MIN_FILES=<n>` | Waits until at least `n` code files changed since the last pass (default 1) |

## The keep-list

When you restore a line deslop removed, or tell it to keep one, it records that line in
`$(git rev-parse --git-common-dir)/deslop-keep` and never cuts it again. The file is
local to your clone and is not committed.

## What it will not do

- Change behaviour, rename things for taste, reorganise files, or touch code outside the
  diff.
- Remove comments that explain why, error handling at real boundaries, licence headers,
  `shortcut:` or `ponytail:` debt markers, or slop-shaped text inside test fixtures.
- Hunt bugs or review security; use `thermos` for that.

## Evals

Cases and how to run them are in [evals/README.md](evals/README.md).
