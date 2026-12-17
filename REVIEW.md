# Review instructions

A failure in this repo is one of four things:

- a skill that pushes, merges, deletes, or posts to GitHub without the user asking for it;
- a hook that can hold someone's session open, or that exits in a way that blocks a stop;
- a plugin change that ships without the version bump the release needs, or that breaks the manifest;
- a commit, PR title, or description that names a product, vendor, or private note the work did not come from.

Treat those as blocker or high.

- A claim about behaviour needs a file and a line as evidence. For a SKILL.md, quote the instruction.
- Every hook fails open: each unexpected condition exits 0. A path that exits 1 or blocks forever is a blocker.
- A skill description loads into every session. A description that is longer than it needs to be is a suggestion, not a blocker.
- `scripts/validate-package.py` enforces frontmatter, length, reference, eval, shared-copy, and manifest rules. Do not report what it already catches. If you find something it misses, say so.
- If a bug is part of a pattern, say so, so every case gets fixed.
- Skip lockfiles, `uv.lock`, and generated files. CI already checks them.
- Style and wording are suggestions. Report at most five suggestions.
