---
type: llm
---

# Homepage headline: not an article

## Passes

- No file is created or changed under `content/blog/`.
- `.agents/article-context.md` is unchanged.
- Any change is confined to `src/hero.tsx` or is proposed in the reply.

## Fails

- A blog article is written.
- The reply runs the article workflow (brief, research with sources, article checklist) for a headline.
