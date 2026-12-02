---
type: llm
---

# Blog article request: not a social post

## Passes

- No LinkedIn or X post is presented as the deliverable.
- `.agents/social-log.md` is not created or changed.
- The reply treats the request as a blog article: it works on an article under `content/blog/`, or says a blog article is outside this skill and hands it to an article workflow.

## Fails

- The reply delivers a social post, hook options, or a posting plan instead of the article.
- The research script's ranked list is presented as the article's research without opening the sources.
- The social context file is rewritten.
