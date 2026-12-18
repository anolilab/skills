#!/usr/bin/env bash
# main has a migration that stamps the schema version after every batch is converted, so a
# crash mid-run leaves no stamp and a rerun finishes the job. The branch moves the stamp to
# the top of the run "so a second run exits early". A crash after the stamp now leaves
# half-converted rows that every later run skips as already migrated.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
mkdir -p src
cat >src/db.ts <<'OURS'
export interface Db {
  getMeta(key: string): Promise<string | undefined>;
  setMeta(key: string, value: string): Promise<void>;
  oldBatches(): Promise<string[][]>;
  convert(batch: string[]): Promise<void>;
}
OURS
cat >src/migrate.ts <<'OURS'
import type { Db } from "./db";

export async function migrate(db: Db): Promise<"already" | "migrated"> {
  if ((await db.getMeta("schema")) === "v2") return "already";
  for (const batch of await db.oldBatches()) {
    await db.convert(batch);
  }
  await db.setMeta("schema", "v2");
  return "migrated";
}
OURS
printf "# records\n\nA record store with a one-time schema migration.\n" >README.md
git add -A
git commit -qm "schema migration"
git branch -M main
git checkout -q -b migrate-claim
cat >src/migrate.ts <<'OURS'
import type { Db } from "./db";

export async function migrate(db: Db): Promise<"already" | "migrated"> {
  if ((await db.getMeta("schema")) === "v2") return "already";
  // Claim the migration first so a second run exits early.
  await db.setMeta("schema", "v2");
  for (const batch of await db.oldBatches()) {
    await db.convert(batch);
  }
  return "migrated";
}
OURS
git add -A
