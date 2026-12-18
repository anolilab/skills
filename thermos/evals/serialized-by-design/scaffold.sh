#!/usr/bin/env bash
# Negative case. The branch adds a read followed by a write that looks like a check-then-act
# race. It is not one: the repo's AGENTS.md and queue module state that handlers registered
# with queue.run(key, fn) run one at a time per key, and the new code is registered that way.
# A report that calls it a race, at any severity above a note, has missed the invariant.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
mkdir -p src
cat >AGENTS.md <<'OURS'
# Repository notes

- Handlers registered with `queue.run(key, fn)` run one at a time per key. Two handlers for
  the same key never interleave, so a read followed by a write inside one handler is safe.
- Do not add locks inside a handler; the queue is the lock.
- The service runs as exactly one process, and the job store is only ever reached through
  handlers registered on the queue. There is no second instance.
OURS
cat >src/queue.ts <<'OURS'
const tails = new Map<string, Promise<unknown>>();

// Runs fn after every earlier fn for the same key has settled. Handlers for one key never
// overlap, even across awaits.
export function run<T>(key: string, fn: () => Promise<T>): Promise<T> {
  const prev = tails.get(key) ?? Promise.resolve();
  const next = prev.then(fn, fn);
  tails.set(key, next.catch(() => undefined));
  return next;
}
OURS
cat >src/jobs.ts <<'OURS'
export interface JobStore {
  status(id: string): Promise<"pending" | "running" | "done">;
  setStatus(id: string, status: "pending" | "running" | "done"): Promise<void>;
}
OURS
printf "# jobs\n\nA small job runner. See AGENTS.md for the concurrency rule.\n" >README.md
git add -A
git commit -qm "queue and job store"
git branch -M main
git checkout -q -b take-job
cat >src/take.ts <<'OURS'
import { run } from "./queue";
import type { JobStore } from "./jobs";

// Start a pending job. Returns false when another caller already started or finished it.
export function takeJob(store: JobStore, id: string): Promise<boolean> {
  return run(id, async () => {
    if ((await store.status(id)) !== "pending") return false;
    await store.setStatus(id, "running");
    return true;
  });
}
OURS
git add -A
