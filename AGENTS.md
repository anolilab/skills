# Repository guide

This repo publishes agent skills. It is consumed by other people's agents, so a skill
landing here is a shipped artifact, not a scratch note.

Before you add or change a plugin, skill, hook, or eval case, read
[docs/authoring.md](docs/authoring.md). It gives the order of work and the checks to run.
Review rules are in [REVIEW.md](REVIEW.md).

## Layout

Each plugin is one directory at the repo root with its own `.claude-plugin/plugin.json`,
`skills/`, `evals/`, and optional `hooks/`. Someone can install `deslop` without taking
anything else, so a plugin never reads files outside its own directory. The `npx`
installer copies a skill directory and nothing above it, which is why hooks and evals sit
at the plugin level.

Not obvious from the tree:

- A new plugin needs a `marketplace.json` entry, a `package.json`, and a line in
  `pnpm-workspace.yaml`. A new skill in an existing plugin needs none of these.
- `shared/` holds files that several skills ship. Edit only the copy in `shared/`, then run
  `python3 scripts/sync-shared.py`. The validator fails when a skill's copy differs.
- Never put a skill under `.claude/skills/` or `.agents/skills/`. The `npx skills` installer
  discovers those, so the skill would ship to everyone. The validator fails if either exists.
- Group skills into one plugin when they share hooks or are always wanted together. Split
  them when someone would want one and not the other.

## Adding a skill

### Frontmatter

Two required fields, both strings.

`name`: lowercase letters, numbers, and hyphens; 64 characters maximum. It cannot contain
`anthropic` or `claude`, which are reserved. Prefer a gerund (`reviewing-prs`) or a plain
action (`deslop`) over a vague noun. Never `helper`, `utils`, or `tools`.

`description`: 1,024 characters maximum, though far shorter is better because it is
preloaded into every session whether or not the skill fires. It must say **what the skill
does and when to use it**, including when not to. Write the "what" clause in the third
person, because the string is injected into a system prompt and a shifting point of view
hurts discovery:

```yaml
# yes
description: Removes AI-generated slop from a branch's changes: ... Use proactively
  once a batch of code edits is finished. Not for bug hunting or refactoring.

# no
description: I can help you clean up your code
description: Helps with code quality
```

Include the literal words a user would type. That is what routing matches on.

### Body

Keep `SKILL.md` under 500 lines. Assume the reader is already a competent engineer: cut
anything a capable agent already knows, and keep only what is specific to this task, this
repo, or this domain. Every paragraph should justify its tokens.

Match specificity to how fragile the task is. Where several approaches are valid, give
direction and let the agent choose. Where a sequence must be exact, give the exact command
and say not to deviate.

Move anything long or lookup-shaped into `references/`. Those files cost nothing until they
are read. Link them **directly from `SKILL.md`**, never from another reference file: nested
links get partially read and produce half-answers. Give any reference file over 100 lines a
table of contents at the top, so a partial read still reveals the full scope.

Offer one default rather than a menu of options. Use forward slashes in every path. Avoid
anything that dates: no "as of 2026", no "the new API".

### Prose

Write it the way you would write for a colleague. No marketing voice, no emoji headers, no
em dashes, no rule-of-three padding, no summary section restating the document. The
`deslop` skill's own catalog is the reference for what to avoid, and it applies to skills
in this repo as much as to the code they review.

## Hooks

Hooks in `hooks/hooks.json` are active for everyone who installs the plugin, so they need a
higher bar than a skill does:

- **Fail open.** Every unexpected condition exits 0. A hook that errors must never be able
  to wedge someone's session.
- **Guard against loops.** A `Stop` hook must read `stop_hook_active` from its stdin payload
  and exit 0 when it is true. Claude Code overrides a Stop hook after eight consecutive
  blocks, and hitting that cap is a bug, not a safety net.
- **Give an opt-out.** An environment variable that disables the hook without uninstalling
  the plugin.
- **Do nothing when there is nothing to do.** Check real state first, such as whether the
  branch actually has changes.
- Mark scripts executable (`chmod +x`) and commit the bit.

`scripts/test-auto-deslop.sh` checks the deslop hook's opt-out, loop guard, dedupe, and
fail-open behaviour against throwaway repos. CI runs it. Add a case there when a hook gains
behaviour.

The repo's own Stop hook, `.claude/hooks/check-plugins.sh`, is not shipped. It runs the
validator when a turn ends with plugin files changed.

## Evals

Every skill gets at least three cases under `<plugin>/evals/<case>/`, each with a
`prompt.md`, a `graders/criteria.md`, and a `scaffold.sh` that builds a throwaway repo for
the case to act on. Mark the scaffolds executable.

The runner needs three things the files cannot imply. A `case.yaml` with
`context.scaffold_script: scaffold.sh`, because `--scaffold` runs only a script a case names.
A `type: llm` frontmatter on each grader, because there is no default type. And the tools:
`prompt.md` frontmatter lists the read-only ones in `allowed_tools`, and the plugin's
`evals/README.md` gives the `--allow-tools` grants (`Write`, `Edit`, `Bash(...)`) the cases
need, since a run removes every tool it was not granted.

Write graders as **Passes** and **Fails** lists of observable outcomes, not impressions.
"The `try`/`catch` around `JSON.parse` is untouched" can be checked; "handles errors
sensibly" cannot.

At least one case must be a **negative case**: input the skill should leave alone. A suite
of only positive cases rewards an over-eager skill, and over-eagerness is the usual way a
skill goes wrong.

`--scaffold` runs author-supplied bash as you, so read the scaffolds first, then run them
inside Claude Code's sandbox:

```bash
claude --settings '{"sandbox": {"enabled": true, "allowUnsandboxedCommands": false}}'
```

The runner adds a no-plugin baseline arm: if a case scores the same without the plugin, the
skill is not earning its place on that case.

Check that the description reads sensibly in the `--list` output, since that is roughly what
an agent sees when deciding whether to fire the skill. Then test on a real task, not by
reading. The failure you are hunting is the skill not firing when it should, or firing when
it should not.

The validator (`scripts/validate-package.py`) enforces the frontmatter, length, reference,
eval, shared-copy, and manifest rules. Read its header rather than memorising them.

CI runs the validator, `claude plugin validate . --strict`, skill discovery, a shell syntax
check, the hook tests, and a step that executes every `scaffold.sh` and fails any that
produces an empty diff. Three other workflows run alongside it, all calling the shared
definitions in `anolilab/workflows`: a Conventional Commits check on the pull request title,
`zizmor` over these workflow files, and an OSSF scorecard. The org's `dependency-review`
workflow checks the release tooling's dependencies on every pull request. It needs
Dependency graph switched on in the repository settings.

Actions are pinned to commit SHAs because tags can be retargeted, and the npm tools to exact
versions so a new release cannot change the result of an unchanged commit. Bump them in
their own commit.

## Releases

Claude Code caches an installed plugin by the `version` in its `plugin.json` and only
fetches it again when that string changes. A merged change that leaves the version alone
never reaches anyone who already installed the plugin.

So versions are not edited by hand. `.github/workflows/semantic-release.yml` runs
multi-semantic-release on every push to `main`. For each plugin directory that received a
`feat`, `fix`, `perf`, or breaking commit since its last `<plugin>@<version>` tag, it writes
the next version into `package.json` and `.claude-plugin/plugin.json` (through
`scripts/release/set-plugin-version.mjs`), adds a `CHANGELOG.md` entry, commits that back as
`chore(release): ...`, tags it, and creates a GitHub release. The shared config is
`scripts/release/plugin.releaserc.json`. Nothing goes to npm, and every `package.json` is
private.

This is why the scope in a pull request title matters: the type decides the bump (`feat` is
minor, `fix` and `perf` are patch, `!` is major), and only commits that touch a plugin's
directory count for that plugin. A `docs`, `test`, `ci`, or `chore` change releases nothing.
Put `[skip release]` in the merge commit to hold a release back.

## Commit messages

Describe the change on its own merits: the behaviour, the defect, the fix. Do not name a
product, package, vendor, or repository that an idea came from, and do not reference private
notes or tickets that identify one. A project name belongs in a commit only when the code is
*about* that project, such as an adapter or a migration guide for it.

**Pull request titles must follow Conventional Commits**, because the title is what the
check reads: `feat(deslop): ...`, `fix: ...`, `ci: ...`, `docs: ...`.
