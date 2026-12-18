#!/usr/bin/env bash
# main erases a user's notes by looping over pages until the cursor is empty. The branch adds
# two new kinds of per-user data. The attachment erase reads only the first page and ignores
# the cursor, so a user with more attachments than one page keeps the rest. Exports are saved
# under the user's id but the erase function never touches them.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
mkdir -p src
cat >src/store.ts <<'OURS'
export interface Page<T> {
  items: T[];
  next: string | null;
}

// Every list call returns at most 100 items.
export interface Store {
  listNotes(userId: string, cursor?: string): Promise<Page<string>>;
  deleteNote(id: string): Promise<void>;
  listAttachments(userId: string, cursor?: string): Promise<Page<string>>;
  deleteAttachment(id: string): Promise<void>;
  saveAttachment(userId: string, name: string): Promise<void>;
  saveExport(userId: string, body: string): Promise<void>;
  listExports(userId: string): Promise<string[]>;
  deleteExport(id: string): Promise<void>;
}
OURS
cat >src/erase.ts <<'OURS'
import type { Store } from "./store";

// Account deletion: remove everything stored for the user.
export async function eraseUser(store: Store, userId: string): Promise<void> {
  let cursor: string | undefined;
  do {
    const page = await store.listNotes(userId, cursor);
    for (const id of page.items) await store.deleteNote(id);
    cursor = page.next ?? undefined;
  } while (cursor);
}
OURS
printf "# notes\n\nNotes per user, with account deletion.\n" >README.md
git add -A
git commit -qm "notes and account deletion"
git branch -M main
git checkout -q -b attachments-and-exports
cat >src/erase.ts <<'OURS'
import type { Store } from "./store";

// Account deletion: remove everything stored for the user.
export async function eraseUser(store: Store, userId: string): Promise<void> {
  let cursor: string | undefined;
  do {
    const page = await store.listNotes(userId, cursor);
    for (const id of page.items) await store.deleteNote(id);
    cursor = page.next ?? undefined;
  } while (cursor);

  const attachments = await store.listAttachments(userId);
  for (const id of attachments.items) await store.deleteAttachment(id);
}
OURS
cat >src/export.ts <<'OURS'
import type { Store } from "./store";

// Saves a downloadable export of the user's notes. The export stays until it is replaced.
export async function exportNotes(store: Store, userId: string, notes: string[]): Promise<void> {
  await store.saveExport(userId, notes.join("\n"));
}
OURS
git add -A
