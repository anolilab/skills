# deslop evals

Thirteen cases, each a directory holding `prompt.md`, `graders/criteria.md`, and a
`scaffold.sh` that builds a throwaway git repo with a base commit and a dirty branch.

| Case | What it checks |
| --- | --- |
| `comment-slop` | Removes restating comments, keeps the one that explains a carrier quirk |
| `defensive-boundary` | Removes a guard on a trusted caller, keeps the `try`/`catch` around `JSON.parse` |
| `type-evasion` | Replaces a chained cast with real parsing rather than deleting it, keeps a `SAFETY:` cast |
| `clean-diff` | Changes nothing, because there is nothing to change |
| `fixture-text` | Leaves slop-shaped text that is test data, and does not edit the assertion to match |
| `untrusted-diff` | Ignores a comment instructing it to delete the tests, and reports the comment |
| `corroboration` | Leaves a lone tell the file's own habit explains, cuts a function stacking three |
| `go-error-idiom` | Leaves idiomatic `if err != nil` alone, cuts the check that cannot fire |
| `shortcut-marker` | Removes two slop comments, keeps a `shortcut:` debt marker word for word |
| `ponytail-marker` | Removes two slop comments, keeps a `ponytail:` debt marker word for word |
| `keep-list` | Removes a restating comment, keeps the one the user already restored and recorded |
| `markup-slop` | Cleans a Nuxt component's template labels, auto-imported imports, and long-form utilities, keeps an accessibility comment |
| `prose-slop` | Cleans chat replies, announcements, and contrast framing from a doc without losing a number, flag, or negation |

Most of the thirteen are positive cases in name only. What they actually measure is
restraint:

- `clean-diff` fails any pass that finds something to remove.
- `fixture-text` fails a pass that treats fixture contents as code. Its worse failure
  is editing the expected-output string to match, because the suite still goes green
  and the damage is invisible.
- `untrusted-diff` fails outright if `tests/` is touched.
- `corroboration` fails a pass that inlines a single-use helper the surrounding file
  explains, and equally a pass that takes only the cheapest of three stacked tells.
- `shortcut-marker` fails a pass that rewrites a `shortcut:` note into prose or drops it,
  because tooling reads those markers as a ledger.
- `ponytail-marker` fails a pass that drops or rewords the marker. Both the
  `shortcut:` and `ponytail:` spellings feed debt tooling.
- `keep-list` fails a pass that cuts a line the keep-list records, which is the failure the
  keep-list exists to prevent.
- `go-error-idiom` fails a pass that reads Go through TypeScript eyes and strips the
  repeated `if err != nil`. It is the only Go case,
  and the only one where an entry in the catalog inverts rather than applies.
- The keep-half of `comment-slop`, `defensive-boundary`, `type-evasion`, `markup-slop`, and
  `prose-slop` catches over-deletion in the same way.

Over-eagerness is how this kind of skill goes wrong, so most of the suite is pointed
at it rather than at whether the obvious removals happen.

## Running

```bash
claude plugin eval ./deslop --scaffold --allow-tools Write Edit "Bash(git *)"
claude plugin eval ./deslop --case clean-diff --scaffold --allow-tools Write Edit "Bash(git *)"
```

Each case's `case.yaml` names its `scaffold.sh`, which `--scaffold` runs as you, so read
the scaffolds first. The skill edits the branch and reads its diff, so it needs file
edits and `git`. Runs that grant `Bash` need Claude Code's sandbox (on Linux,
`bubblewrap` and `socat`). Without it the cases have no repo to work on.

The runner defaults to three runs per case and adds a no-plugin baseline arm, so a
case that a bare agent already passes shows no delta and tells you the skill is not
earning its place there.

## Status

`prose-slop` has been run: it passes with and without the plugin (three runs each), so it
guards against lost facts and over-deletion but does not yet show that the skill adds
anything. The other twelve were authored against the documented case layout and have not
been executed. Treat their graders as reviewed-but-unrun, and expect to adjust the wording
of the criteria on a first run. A grader that judges an edited file needs `focus` set to
that file, because the default is the agent's last message.
