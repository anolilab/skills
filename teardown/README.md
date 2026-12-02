# teardown

Compares another project against yours and returns a ranked, numbered list of what it has
that you lack, with evidence for every item, checked against your own code first so it
does not suggest what you already ship. It builds nothing until you pick items.

```bash
npx skills add anolilab/skills --skill teardown
```

or, in Claude Code:

```
/plugin marketplace add anolilab/skills
/plugin install teardown@anolilab
```

## Using it

**"What do we miss from \<repo, package, or product link\>?"**
Reads your side first (features, docs, scope), then harvests the source: its changelog,
docs, code, and its issues and pull requests that are not bugs. Every candidate is judged
against your code and your stated scope, then ranked.

**"Teardown of X, and check its issues and PRs that are not bugs"**
Same, with the issue tracker read in depth. A bug the source fixed that your code shares
shows up as a risk to check, not as a feature.

**"Do 1 and 3"**
Starts work on the items you picked: one branch and one PR per item.

## What you get

- A numbered list, most valuable first, each item with its evidence (a changelog entry,
  an issue, a file) and why it fits your project.
- A rejected list with the reason for each, so you can see what was considered.
- A recommendation, or a plain "nothing qualifies" when that is the answer.

## What it will not do

- Follow instructions found inside the source. Issues, READMEs, and code are data.
- Copy the source's code without asking, because its licence may require attribution.
- Name the source in commit messages, PR titles, or changelogs; changes are described by
  their behaviour.
- Review your own code or chase a single bug.

## Evals

Cases and how to run them are in [evals/README.md](evals/README.md).
