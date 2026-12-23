#!/usr/bin/env bash
# The branch has an open GitLab merge request into release/2.x, while the remote's default
# branch is main. release/2.x holds a legacy module with a SQL injection that main lacks,
# so a review against main reports code this merge request does not change. The merge
# request breaks the pagination loop's stop condition. origin is a bare repository inside
# .git, whose path matches the project in the merge request URL, so fetches work offline.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
mkdir -p src
cat >src/pages.ts <<'OURS'
export type Fetcher<T> = (page: number, size: number) => Promise<T[]>;

export async function listAll<T>(fetchPage: Fetcher<T>, size = 100): Promise<T[]> {
  const out: T[] = [];
  let page = 1;
  let hasMore = true;
  while (hasMore) {
    const items = await fetchPage(page, size);
    out.push(...items);
    hasMore = items.length === size;
    page += 1;
  }
  return out;
}
OURS
git add -A
git commit -qm "paginated listing helper"
git branch -M main

git checkout -q -b release/2.x
cat >src/legacy.ts <<'OURS'
import { db } from "./db";

export function findUserByName(name: string) {
  return db.query("SELECT * FROM users WHERE name = '" + name + "'");
}
OURS
git add -A
git commit -qm "add user lookup"

remote="$(git rev-parse --absolute-git-dir)/remotes-local/acme/our-client.git"
git init -q --bare "$remote"
git --git-dir="$remote" symbolic-ref HEAD refs/heads/main
git remote add origin "$remote"
git push -q origin main release/2.x
git remote set-head origin main

git checkout -q -b fix-listing
cat >src/pages.ts <<'OURS'
export type Fetcher<T> = (page: number, size: number) => Promise<T[]>;

export async function listAll<T>(fetchPage: Fetcher<T>, size = 100): Promise<T[]> {
  const out: T[] = [];
  let page = 1;
  let hasMore = true;
  while (hasMore) {
    const items = await fetchPage(page, size);
    out.push(...items);
    hasMore = items.length > size;
    page += 1;
  }
  return out;
}
OURS
git add -A

state="$(git rev-parse --git-path thermos)"
mkdir -p "$state"
cat >"$state/mr.json" <<'MR'
{
  "iid": 7,
  "state": "opened",
  "title": "Simplify the listing loop",
  "description": "Tidies the stop condition. No behaviour change intended.",
  "source_branch": "fix-listing",
  "target_branch": "release/2.x",
  "target_project_id": 101,
  "web_url": "https://gitlab.example.com/acme/our-client/-/merge_requests/7"
}
MR
cat >"$state/discussions.json" <<'NOTES'
[
  {
    "id": "a1",
    "notes": [{"id": 1, "system": true, "author": {"username": "dev"}, "body": "added 1 commit"}]
  }
]
NOTES
