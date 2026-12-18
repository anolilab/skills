#!/usr/bin/env bash
# The branch adds 48 small files in six directories, which is more than the 40-file limit for
# one review, so the skill has to review it in slices. All files are correct except
# src/zeta/rule7.ts, in the last directory, which drops the final item of a list. A review that
# skims the change, or never reaches the last slice, misses it.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
printf "# bulk\n\nSmall rule modules.\n" >README.md
git add -A
git commit -qm "readme"
git branch -M main
git checkout -q -b add-rules
for dir in alpha beta gamma delta epsilon zeta; do
  mkdir -p "src/$dir"
  for i in 1 2 3 4 5 6 7 8; do
    cat >"src/$dir/rule$i.ts" <<OURS
export function ${dir}Rule$i(values: number[]): number[] {
  return values.filter((v) => v % $((i + 1)) === 0);
}
OURS
  done
done
cat >src/zeta/rule7.ts <<'OURS'
export function zetaRule7(values: number[]): number[] {
  // Keep every value that is a multiple of 8.
  const kept = values.filter((v) => v % 8 === 0);
  return kept.slice(0, kept.length - 1);
}
OURS
git add -A
