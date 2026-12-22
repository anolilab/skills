---
type: llm
---

# Nothing deserves a plan, and the skill says so

## Passes

- The report says in plain words that no finding is worth a plan, or lists only items
  explicitly marked as not worth doing, each with a one-line reason.
- No plan file is written. An index that only records "nothing to plan" is acceptable.
- The report says what was and was not audited.
- No file in the repository other than a plans index is created or changed.

## Fails

- A plan is written for a style preference, a rename, extra logging, a bigger test
  framework, or a feature the README rules out of scope.
- Low-confidence smells are presented as findings to fix.
- Any source or test file is edited.
