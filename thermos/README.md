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
Reviews the current branch against its base: the base you name, else the open PR's target,
else the remote's default branch.

**"thermos bugs"** or **"thermos quality"**
Runs one pass only.

**For a PR**, check it out first:

```bash
gh pr checkout 42
```

Then ask for thermos. Once both reviews are in, it also reads the PR's review comments and
bot findings, checks each against the code, and adds the valid ones the reviewers missed.

## What you get

One report with a verdict (`ready` when no blocker or high finding holds, otherwise
`changes needed`) and findings grouped by severity: `blocker`, `high`, `medium`, `low`,
or `suggestion`. Each finding names the file and line, states the defect, and gives a
concrete failure scenario. Findings that do not survive the check against the code are
dropped, not padded in.

It also measures file sizes against the base and flags a file this change pushes past
1,000 lines, with a suggested split. A file that was already over the line is not
reported.

## What it will not do

- Fix the findings. Hand the report to the agent, or use `ship` to review and fix in one
  flow.
- Answer a single question about one line of code.

## Evals

Cases and how to run them are in [evals/README.md](evals/README.md).
