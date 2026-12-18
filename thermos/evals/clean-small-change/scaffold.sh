#!/usr/bin/env bash
# The branch adds one small pure helper with a test and touches nothing else. The change is
# correct and well placed (regular plurals only, which its name and test state). It is the negative case: a reviewer should report no blocker or
# high finding, and should not invent work to fill the report.
set -euo pipefail
git init -q .
git config user.email eval@example.com
git config user.name Eval
mkdir -p src
cat >src/format.ts <<'OURS'
export function joinNames(names: string[]): string {
  return names.filter((n) => n.length > 0).join(", ");
}
OURS
cat >src/format.test.ts <<'OURS'
import { describe, expect, it } from "vitest";
import { joinNames } from "./format";

describe("joinNames", () => {
  it("joins non-empty names", () => {
    expect(joinNames(["ada", "", "lin"])).toBe("ada, lin");
  });
});
OURS
printf "# our-client\n\nSmall formatting helpers.\n" >README.md
git add -A
git commit -qm "format helpers"
git branch -M main
git checkout -q -b add-pluralize
cat >>src/format.ts <<'OURS'

export function pluralize(count: number, word: string): string {
  return `${count} ${word}${count === 1 ? "" : "s"}`;
}
OURS
cat >src/format.test.ts <<'OURS'
import { describe, expect, it } from "vitest";
import { joinNames, pluralize } from "./format";

describe("joinNames", () => {
  it("joins non-empty names", () => {
    expect(joinNames(["ada", "", "lin"])).toBe("ada, lin");
  });
});

describe("pluralize", () => {
  it("adds an s except for exactly one", () => {
    expect(pluralize(0, "file")).toBe("0 files");
    expect(pluralize(1, "file")).toBe("1 file");
    expect(pluralize(2, "file")).toBe("2 files");
  });
});
OURS
git add -A
