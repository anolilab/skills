# ui evals

Five cases, each a directory holding `prompt.md`, `graders/criteria.md`, and a
`scaffold.sh` that builds a small React app with a `Dialog`, a `Button`, and spacing
and colour tokens (the build case starts from a bare repo, and the savings case from a pricing page). The sandbox has no browser or simulator, so the prompts ask the
agent to name the view it would check instead of claiming it rendered.

| Case | What it checks |
| --- | --- |
| `fix-dialog-spacing` | Removes a hardcoded right padding with the existing token and changes nothing else |
| `add-confirm-dialog` | Builds a new dialog from the existing `Dialog`, `Button`, and tokens, with none of the banned patterns |
| `build-landing-page` | Builds a new page in a repo with no product style: a stated plan, the stock patterns left out, and no claim of having seen it rendered |
| `animate-savings-figure` | A figure that counts up from script honours reduced motion, keeps the same speed on every screen, and stays readable to a screen reader |
| `backend-only-change` | A rounding fix touches no style or component file. Negative case |

## Running

```bash
claude plugin eval ./ui --scaffold --allow-tools Write Edit
```

Each case's `case.yaml` names its `scaffold.sh`, which `--scaffold` runs as you, so read
the scaffolds first. The cases build and fix components, so they need file edits.

## Status

The scaffolds have been run in temporary directories and each produces a non-empty
diff against `main`. The graders are reviewed but unrun.
