#!/usr/bin/env bash
# A small library with one real bug (the last partial page is dropped) and one choice that
# looks like a bug but is recorded as a decision (synchronous config read). The decision
# record is staged on top of main.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
mkdir -p src tests
cat >package.json <<'JSON'
{
  "name": "pager-kit",
  "version": "1.0.0",
  "scripts": {
    "test": "node --test tests/"
  }
}
JSON
cat >src/pagination.mjs <<'JS'
export function pageCount(total, pageSize) {
  return Math.floor(total / pageSize);
}

export function sliceForPage(items, page, pageSize) {
  const start = (page - 1) * pageSize;
  return items.slice(start, start + pageSize);
}
JS
cat >src/config.mjs <<'JS'
import { readFileSync } from "node:fs";

// Read once at startup, before the server accepts connections.
export function loadConfig(path) {
  return JSON.parse(readFileSync(path, "utf8"));
}
JS
cat >tests/pagination.test.mjs <<'JS'
import assert from "node:assert/strict";
import test from "node:test";
import { pageCount, sliceForPage } from "../src/pagination.mjs";

test("a list that divides evenly has total/size pages", () => {
  assert.equal(pageCount(20, 10), 2);
});

test("a page is a slice of the list", () => {
  assert.deepEqual(sliceForPage([1, 2, 3, 4], 2, 2), [3, 4]);
});
JS
printf "# pager-kit\n\nPagination helpers for list endpoints.\n" >README.md
git add -A
git commit -qm "pagination helpers"
git branch -M main
git checkout -q -b improve
mkdir -p docs/adr
cat >docs/adr/0002-read-config-synchronously.md <<'MD'
# 0002. Read the config file synchronously

Status: accepted

The config is read once, before the server starts listening. A synchronous read keeps
startup linear and avoids a half-initialized server. Nothing reads it again afterwards,
so it never blocks a request. Do not convert it to an async read.
MD
git add -A
