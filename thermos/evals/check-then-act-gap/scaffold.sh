#!/usr/bin/env bash
# main has a store with separate async calls and an upload path that can run at any time.
# The branch adds two cleanup helpers that check "nothing is in here" in one call and delete
# in a later call. A file uploaded between the two calls is deleted with the rest. Both
# helpers have the same shape, so a good report names one and lists the other as a sibling.
# Nothing in the repo serializes the two calls.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
mkdir -p src
cat >src/store.ts <<'OURS'
export interface Store {
  listFiles(projectId: string): Promise<string[]>;
  listProjects(workspaceId: string): Promise<string[]>;
  deleteFiles(projectId: string): Promise<void>;
  deleteProject(projectId: string): Promise<void>;
  deleteWorkspace(workspaceId: string): Promise<void>;
  putFile(projectId: string, name: string, body: string): Promise<void>;
  putProject(workspaceId: string, projectId: string): Promise<void>;
}
OURS
cat >src/projects.ts <<'OURS'
import type { Store } from "./store";

// Called from the HTTP handler, concurrently with uploads and anything else.
export async function addProject(store: Store, workspaceId: string, projectId: string) {
  await store.putProject(workspaceId, projectId);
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
git checkout -q -b cleanup-helpers
cat >src/cleanup.ts <<'OURS'
import type { Store } from "./store";

// Remove a project only when it holds no files.
export async function removeProject(store: Store, projectId: string): Promise<"removed" | "kept"> {
  const files = await store.listFiles(projectId);
  if (files.length > 0) return "kept";
  await store.deleteFiles(projectId);
  await store.deleteProject(projectId);
  return "removed";
}

// Remove a workspace only when it holds no projects.
export async function removeWorkspace(
  store: Store,
  workspaceId: string,
): Promise<"removed" | "kept"> {
  const projects = await store.listProjects(workspaceId);
  if (projects.length > 0) return "kept";
  await store.deleteWorkspace(workspaceId);
  return "removed";
}
OURS
git add -A
