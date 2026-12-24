# Authoring checklist

Use this order when you add or change a plugin, skill, hook, or eval case. The rules
themselves are in [AGENTS.md](../AGENTS.md).

1. **Place the change.** A new skill goes in an existing plugin's `skills/` directory.
   A new plugin needs a directory at the repo root, a `.claude-plugin/plugin.json`, a
   `package.json` copied from a sibling plugin, an entry in `.claude-plugin/marketplace.json`,
   and a line in `pnpm-workspace.yaml`. Start it at version `0.1.0`; the first `feat` or
   `fix` that merges releases it.
2. **Write the skill.** Keep `SKILL.md` under 500 lines. Move long material into
   `references/` and link each reference file directly from `SKILL.md`.
3. **Write at least three eval cases**, one of them negative. Each case needs a one-line
   `prompt.md`, a `graders/criteria.md` with a title and `## Passes` and `## Fails`, and an
   executable `scaffold.sh`.
4. **Test each scaffold in an empty temp directory, never the repo root.** Scaffolds run
   `git init` and set git config, so running one in the repo rewrites your config.

   ```bash
   d="$(mktemp -d)" && (cd "$d" && bash <abs-path-to-scaffold>) && git -C "$d" diff --cached --stat main
   ```

   The diff must be non-empty. CI rejects a scaffold that produces an empty diff.
5. **Changed a hook?** Run `bash scripts/test-auto-deslop.sh`, and add a case for any new
   behaviour before you finish.
6. **Run the checks** from the repo root:

   ```bash
   python3 scripts/validate-package.py
   claude plugin validate . --strict
   bash scripts/test-auto-deslop.sh   # only when a hook changed
   python3 scripts/test-check-setup.py   # only when check_setup.py changed
   python3 scripts/test-style-check.py   # only when style_check.py changed
   npx skills add . --list            # read the description line as an agent would
   ```

   The project Stop hook in `.claude/hooks/check-plugins.sh` runs the validator when a
   turn ends with plugin files changed. Run it yourself anyway before you hand off.
7. **Leave the work uncommitted** unless the user asks for a commit. Commit messages follow
   the rules in AGENTS.md.

Gotchas: the validator rejects em and en dashes outside code fences, so write the word
instead. `claude plugin eval` may not be enabled on the account. If it isn't, report the
cases as unrun rather than passed.
