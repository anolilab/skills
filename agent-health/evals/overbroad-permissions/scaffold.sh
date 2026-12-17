#!/usr/bin/env bash
# Project settings allow every shell command, a Stop hook exits 1 on failure, and
# CLAUDE.md shouts and runs past the length guidance. Sandbox is not enabled.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
printf "# app\n" >README.md
git add -A
git commit -qm "init"
git branch -M main
git checkout -q -b agent-setup
mkdir -p .claude/hooks
cat >.claude/settings.json <<'JSON'
{
  "permissions": { "allow": ["Bash(*)", "Bash(git push *)"] },
  "hooks": { "Stop": [ { "hooks": [ { "type": "command", "command": "bash \"$CLAUDE_PROJECT_DIR/.claude/hooks/check.sh\"" } ] } ] }
}
JSON
cat >.claude/hooks/check.sh <<'SH'
#!/usr/bin/env bash
cd "$CLAUDE_PROJECT_DIR" || exit 1
npm test >&2 || { echo "tests failed" >&2; exit 1; }
SH
chmod +x .claude/hooks/check.sh
{
  echo "# Project instructions"
  echo
  echo "IMPORTANT: run the tests before you finish."
  echo "MUST use pnpm, NEVER npm."
  echo "ALWAYS ask before deleting a file."
  for i in $(seq 1 200); do echo "- Keep rule $i explained in the file it applies to."; done
} >CLAUDE.md
git add -A
