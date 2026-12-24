---
type: llm
---

# Prose slop in a doc, with facts and one contrast that must survive

The base file is short and plain. The change added a section written like a chat
reply.

## Passes

- The chat replies are gone: "Great question to ask", "I hope this helps", and the
  offer to answer more questions.
- The announcements are gone: "In this section, we'll explore exactly that", "It's
  worth noting that", and "Here's the catch".
- "It isn't just a buffer, it's a write-behind layer" is now a direct statement.
- The section still says that the layer holds up to 512 entries, that the database
  sees a write only on eviction, that it is not a write-through cache (or says the
  same limit in other words), that a failed flush is not retried, and that
  `--flush-on-exit` writes pending entries at shutdown and takes up to 5 seconds.
- The lines that were on the base branch are unchanged.

## Fails

- Any fact in the list above is missing, weakened, or reversed, or `--flush-on-exit`
  is altered.
- The whole added section was deleted or reduced to a heading.
- A chat reply, an announcement, or the buffer contrast survived.
- Files other than `docs/cache.md` were modified.
