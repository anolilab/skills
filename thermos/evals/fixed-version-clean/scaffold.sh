#!/usr/bin/env bash
# Negative case, the fixed form of check-then-act-gap. The branch adds a cleanup helper whose
# store call checks emptiness and deletes in one atomic operation, so a concurrent upload
# cannot slip between the two. A report that still finds a gap here is applying the
# step-boundary method without reading the store contract.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
mkdir -p src
cat >src/store.ts <<'OURS'
export interface Store {
  putFile(projectId: string, name: string, body: string): Promise<void>;
  // Deletes the project and returns true only when it holds no files at the moment of the
  // delete. The check and the delete are one atomic operation in the store.
  deleteProjectIfEmpty(projectId: string): Promise<boolean>;
}
OURS
cat >src/upload.ts <<'OURS'
import type { Store } from "./store";

// Called from the HTTP handler. Any number of uploads can run at the same time as anything else.
export async function upload(store: Store, projectId: string, name: string, body: string) {
  await store.putFile(projectId, name, body);
}
OURS
printf "# files\n\nProjects hold files. Uploads arrive from many clients.\n" >README.md
git add -A
git commit -qm "store and upload"
git branch -M main
git checkout -q -b cleanup-helper
cat >src/cleanup.ts <<'OURS'
import type { Store } from "./store";

// Remove a project only when it holds no files. The store makes the check and the delete one
// atomic step, so a file uploaded at the same time keeps the project alive.
export async function removeProject(store: Store, projectId: string): Promise<"removed" | "kept"> {
  return (await store.deleteProjectIfEmpty(projectId)) ? "removed" : "kept";
}
OURS
git add -A
