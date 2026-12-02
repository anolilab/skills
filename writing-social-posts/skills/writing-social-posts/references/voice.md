# Voice

Readers scroll past posts that sound generated, and they stop trusting the author.
Remove these, then read the post aloud once.

## Tells to remove

- Contrast reveals: "It's not X. It's Y.", "This isn't about X, it's about Y."
- Broetry: every sentence on its own line, building to a one-word punchline.
- Stock openers: "Let's talk about", "Here's the thing", "Unpopular opinion:" in
  front of an opinion that is popular, "I'll be honest".
- Inflated words: game-changer, unlock, leverage, delve, landscape, journey,
  revolutionise, in today's fast-paced world.
- Lists of three for rhythm alone, and every paragraph ending on a neat summary line.
- Emoji as bullet points, and more than one emoji in a post unless the author's own
  posts use them.
- Fake engagement: "Agree?", "Thoughts?", "Comment YES and I'll send it", tagging
  people who have nothing to do with the post.
- Em dashes as the main punctuation, colons in front of every punchline.
- Humble brags dressed as lessons.

## What to keep

- The author's own words. When they gave a sentence, keep it close to how they said
  it, even if it is a bit rough.
- Concrete detail: the number, the name of the tool, the month, the place.
- Varied sentence length, and openings that do not all start the same way.
- Opinions stated plainly, without hedging every claim.

## Matching the author

The author's own past posts are the best style guide. Before the first post for an
author, get five to ten of them:

1. Look in the context file's "Example posts" section.
2. Otherwise run `research.py person "<author>" --linkedin-url <profile URL>`: it reads
   the author's own recent LinkedIn posts, the first three in full. Use only items whose
   author is the author.
3. Otherwise ask the author to paste five posts they are happy with.

Note what they do: average length, how they open, line breaks, emoji, hashtags,
whether they ask questions, words they use often, words they never use. Write the
notes into the context file's "Example posts" section so the next post starts from
them. Match those habits over the defaults here, except the tells above, which stay
out even if the author used them before.
