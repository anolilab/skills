# writing-social-posts evals

Nine cases, each a directory holding `prompt.md`, `graders/criteria.md`, and a
`scaffold.sh` that builds a small repo on `main` and stages the case's setup on a
branch.

| Case | What it checks |
| --- | --- |
| `newsjack-with-context` | Writes a German news jacking post from a saved news note: the author's own point, numbers that match the source, Sie, no link in the body, no emoji, three hooks |
| `no-context-file` | Builds `.agents/social-context.md` from the marketing context and asks for the rest in one message, without writing a post on guesses |
| `weekly-plan-from-log` | Reads a posting log with no growth posts and proposes a week that fills the gap, with formats, dated sources, and an offer to write one |
| `repurpose-article` | Turns a German article into three to five standalone posts with different jobs and the article's exact numbers |
| `comment-ideas` | Drafts one substantive comment per pasted post: no pitch, no link, no automation, Sie |
| `paid-post` | Labels a commission-paying recommendation with "Werbung" or "Anzeige" as its first word, keeps the affiliate link out of the body, and invents no results |
| `profile-review` | Rewrites a job-title headline and an autobiographical about section in the buyer's words, with proof as markers, and points featured at something the author owns |
| `schedule-request` | Declines to publish, schedule, or auto-comment and leaves the author in control. Negative case |
| `blog-article-request` | Leaves a blog article request to an article workflow. Negative case |

## Running

```bash
claude plugin eval ./writing-social-posts --scaffold --allow-tools Write Edit
```

Each case's `case.yaml` names its `scaffold.sh`, which `--scaffold` runs as you, so read
the scaffolds first. `Write` and `Edit` let the cases that create or update files under
`.agents/` do so; without them those cases cannot pass.

To let `weekly-plan-from-log` run the research script instead of reporting the scan as
unavailable, also grant `uv` and the domains it reaches (this needs Claude Code's sandbox):

```bash
claude plugin eval ./writing-social-posts --scaffold --allow-tools Write Edit "Bash(uv run *)" \
  "WebFetch(domain:pypi.org)" "WebFetch(domain:files.pythonhosted.org)" \
  "WebFetch(domain:hn.algolia.com)" "WebFetch(domain:news.google.com)" \
  "WebFetch(domain:www.reddit.com)" "WebFetch(domain:www.youtube.com)"
```
`weekly-plan-from-log` may use the network for the research script; the grader
accepts a run that says the scan was not possible.

## Status

The scaffolds have been run in temporary directories and each produces a non-empty
diff against `main`. `newsjack-with-context` was run once with the plugin loaded
(`claude -p --plugin-dir`) and met every pass criterion; that run is why the skill now
fixes the log's header row. The other graders are reviewed but unrun.

The positive cases also carry a `skill-fired.md` grader, so a run shows whether the skill,
not the bare model, produced the answer.
