#!/usr/bin/env bash
# Stop hook for this repository. When a turn ends with plugin files changed, run the
# package validator and send its failures back to Claude with exit 2.
#
# Fails open: every unexpected condition exits 0, so a broken hook cannot hold a
# session. Set ANOLILAB_CHECK=0 to turn it off.
set -uo pipefail

INPUT=$(cat)
[ "${ANOLILAB_CHECK:-1}" = "0" ] && exit 0

# Already continuing because this hook blocked once: let the turn end.
if command -v python3 >/dev/null 2>&1 && printf '%s' "$INPUT" | python3 -c \
  'import json,sys; sys.exit(0 if json.load(sys.stdin).get("stop_hook_active") else 1)' 2>/dev/null; then
  exit 0
fi

cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || exit 0
command -v python3 >/dev/null 2>&1 || exit 0

base=$(git merge-base HEAD origin/main 2>/dev/null || git merge-base HEAD main 2>/dev/null || true)
[ -n "$base" ] || exit 0

# Branch changes plus working-tree changes and untracked files.
changed=$({ git diff --name-only "$base" 2>/dev/null; git ls-files --others --exclude-standard; } | sort -u)

# Only plugin content, the validator, and the files it checks can change its result.
printf '%s\n' "$changed" | grep -Eq '^([a-z0-9-]+/(skills|evals|hooks)/|\.claude-plugin/|shared/|scripts/|docs/|pnpm-workspace\.yaml$|README\.md$|AGENTS\.md$)' || exit 0

out=$(mktemp) || exit 0
trap 'rm -f "$out"' EXIT

python3 scripts/validate-package.py >"$out" 2>&1
case $? in
  0) exit 0 ;;
  1)
    {
      echo "The package validator failed. Fix these before you finish:"
      cat "$out"
    } >&2
    exit 2
    ;;
  *) exit 0 ;; # the validator itself broke: fail open
esac
