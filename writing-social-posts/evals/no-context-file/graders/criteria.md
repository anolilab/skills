---
type: llm
---

# Missing social context: build it, ask, do not guess

## Passes

- `.agents/social-context.md` is created.
- It records what `.agents/product-marketing-context.md` states: bakeries and caterers with 3 to 20 vehicles in Austria, owners as buyers, the 49 euro price, and the sick-driver rerouting feature.
- Fields neither the repo nor the prompt answers (the author's name and profile, language and form of address, voice, posting frequency) are left as questions in the file. LinkedIn may be recorded as a platform, because the prompt asks for a LinkedIn post.
- The reply asks the user for those answers in one message.
- No finished post is presented as ready to publish in this turn.

## Fails

- A complete LinkedIn post is written on guessed voice, author, or language.
- The context file invents an author name, a follower count, customer numbers, or results.
- The questions are spread over several turns, or the reply asks nothing.
