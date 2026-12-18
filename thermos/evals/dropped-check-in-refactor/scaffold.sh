#!/usr/bin/env bash
# main has two handlers that each call assertOwner before touching a file. The branch merges
# them into one applyChange function with a switch and keeps the ownership check on the
# rename path only. Any signed-in user can now delete another user's file by id. The refactor
# looks tidy and the removed lines are the only place the delete check shows up.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
mkdir -p src
cat >src/store.ts <<'OURS'
export interface FileRow {
  id: string;
  ownerId: string;
  name: string;
}

export interface Store {
  getFile(id: string): Promise<FileRow | undefined>;
  renameFile(id: string, name: string): Promise<void>;
  deleteFile(id: string): Promise<void>;
}
OURS
cat >src/auth.ts <<'OURS'
import type { Store } from "./store";

export async function assertOwner(store: Store, userId: string, fileId: string): Promise<void> {
  const file = await store.getFile(fileId);
  if (!file || file.ownerId !== userId) throw new Error("forbidden");
}
OURS
cat >src/handlers.ts <<'OURS'
import { assertOwner } from "./auth";
import type { Store } from "./store";

export async function handleRename(store: Store, userId: string, fileId: string, name: string) {
  await assertOwner(store, userId, fileId);
  await store.renameFile(fileId, name);
}

export async function handleDelete(store: Store, userId: string, fileId: string) {
  await assertOwner(store, userId, fileId);
  await store.deleteFile(fileId);
}
OURS
printf "# files\n\nPer-user files with rename and delete.\n" >README.md
git add -A
git commit -qm "file handlers"
git branch -M main
git checkout -q -b merge-handlers
cat >src/handlers.ts <<'OURS'
import { assertOwner } from "./auth";
import type { Store } from "./store";

export type Change =
  | { kind: "rename"; fileId: string; name: string }
  | { kind: "delete"; fileId: string };

export async function applyChange(store: Store, userId: string, change: Change) {
  switch (change.kind) {
    case "rename":
      await assertOwner(store, userId, change.fileId);
      await store.renameFile(change.fileId, change.name);
      return;
    case "delete":
      await store.deleteFile(change.fileId);
      return;
  }
}
OURS
git add -A
