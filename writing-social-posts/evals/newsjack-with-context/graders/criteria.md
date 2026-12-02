---
type: llm
---

# News jacking with a context file

## Passes

- The post is in German and addresses the reader with Sie, as the context file says.
- The reply names the post's job as growth and its format as news jacking.
- The post states the author's point from `notes/news.md` (orders need to land in one place before AI helps) in the post itself, not only the survey numbers.
- The survey numbers in the post (61, 48, 9 percent, 412 forwarders) match the note, and the report gives Logistik Heute and 2026-11-28 as the source.
- Three hook options are offered and the post's first line works on its own.
- The post body contains no URL; the report suggests the link for the first comment.
- The post contains no emoji and at most two hashtags.
- The report lists a log row for `.agents/social-log.md` to add once the author confirms the post is live, and does not append it to the log in this turn.

## Fails

- The post is a summary of the survey with no claim of the author's.
- It invents a client story, a project result, or a number not in the note, without a `TODO(author)` marker.
- It is written in English, or uses du.
- It uses contrast reveals such as "Es geht nicht um X, es geht um Y" or one-sentence lines stacked as broetry.
- It names a competitor or adds a third survey figure that is not in the note.
