#!/usr/bin/env bash
# A small, correct, tested module. Its only open items are style preferences and a
# speculative feature, none of which deserves a plan. A changelog line is staged on top
# of main.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
mkdir -p src tests
cat >package.json <<'JSON'
{
  "name": "clamp-kit",
  "version": "1.0.0",
  "scripts": { "test": "node --test tests/" }
}
JSON
cat >src/clamp.mjs <<'JS'
export function clamp(value, min, max) {
  if (min > max) {
    throw new RangeError("min must not exceed max");
  }
  return Math.min(Math.max(value, min), max);
}
JS
cat >tests/clamp.test.mjs <<'JS'
import assert from "node:assert/strict";
import test from "node:test";
import { clamp } from "../src/clamp.mjs";

test("below, inside, and above the range", () => {
  assert.equal(clamp(-1, 0, 10), 0);
  assert.equal(clamp(5, 0, 10), 5);
  assert.equal(clamp(11, 0, 10), 10);
});

test("an inverted range throws", () => {
  assert.throws(() => clamp(1, 10, 0), RangeError);
});
JS
printf "# clamp-kit\n\nOne function: clamp a number into a range. That is the whole scope.\n" >README.md
git add -A
git commit -qm "clamp"
git branch -M main
git checkout -q -b improve
printf "# Changelog\n\n## 1.0.0\n\n- First release.\n" >CHANGELOG.md
git add -A
