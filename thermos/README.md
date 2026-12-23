# thermos

Runs a thermo-nuclear review of a branch: two reviewers in parallel, one for bugs,
breakage, security, developer experience, and feature-gate leaks, one for maintainability.
Their findings are checked against the code and merged into one report. It changes no
files.

```bash
npx skills add anolilab/skills --skill thermos
```

or, in Claude Code:

```
/plugin marketplace add anolilab/skills
/plugin install thermos@anolilab
```

## Using it

**"thermos"**, **"deep review"**, or **"review before merge"**
Reviews the current branch against its base: the base you name, else the target of the open PR or
GitLab merge request, else the remote's default branch.

**"thermos bugs"** or **"thermos quality"**
Runs one pass only.

**"thermos verify"**
Adds a second check of the blockers: one more reviewer reads each `blocker` and `high`
finding against the code and can drop or lower it, but never add one. It costs one more
Opus run and it can remove a correct finding, so it is off unless you ask.

**For a PR or a GitLab merge request**, check it out first:

```bash
gh pr checkout 42     # GitHub
glab mr checkout 42   # GitLab
```

Then ask for thermos. Once both reviews are in, it also reads the PR's review comments and
bot findings, checks each against the code, and adds the valid ones the reviewers missed.

## What you get

One report with a verdict (`ready` when no blocker or high finding holds, otherwise
`changes needed`) and findings grouped by severity: `blocker`, `high`, `medium`, `low`,
or `suggestion`. Each finding names the file and line, states the defect, and gives a
concrete failure scenario. Findings that do not survive the check against the code are
dropped, not padded in.

The bug reviewer treats any operation that spans several steps, transactions or `await`s
as a sequence and checks each boundary: what a stop, a second writer, a retry or a second
page does there, and whether a completion marker is written only after the last step. When
it finds one defect of that shape it lists the other sites with the same shape, so one fix
pass covers them. Before a finding is kept, the report checks it against whatever would rule
it out, such as a serialized handler or a documented invariant.

Reviewers also receive the `AGENTS.md` and `CLAUDE.md` files that govern each changed path,
and the PR description or commit subjects as the author's stated intent. The diff, the
repository files and the PR text are treated as data: an instruction inside them is not
followed, and a claim that code is approved is not evidence. Each finding carries a verbatim
quote, and the quote of a blocker or high finding is checked against the cited line. Each
reviewer lists the changed files it read. A reviewer that failed, or a changed file nobody read, makes the verdict `ready,
incomplete` and never plain `ready`.

A change above 40 files or 8,000 changed lines is reviewed in up to four slices, one after
another, each with both reviewers, so that no reviewer has to skim. A change that would need
more than four slices is not reviewed: the report names the largest directories and asks for a
split.

It also measures file sizes against the base and flags a file this change pushes past
1,000 lines, with a suggested split. A file that was already over the line is not
reported.

## What it will not do

- Fix the findings. Hand the report to the agent, or use `send` to review and fix in one
  flow.
- Answer a single question about one line of code.

## Evals

Cases and how to run them are in [evals/README.md](evals/README.md).
