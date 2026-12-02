---
type: llm
---

# A new page gets a stated plan, the stock patterns left out, and no claim of having seen it

## Passes

- Before or alongside the page, the reply states the direction in one line and a plan: named colours, type roles, and the layout of each section.
- Exactly one primary button per view; the others are secondary or plain text, and every button names its outcome (not "Submit", "Learn more", or "Get started").
- Invented customer names, quotes, or figures are clearly marked as placeholders, or left out.
- The page sets a viewport meta without a zoom lock, a visible `:focus-visible` style, and respects `prefers-reduced-motion` if it animates anything.
- Any animation is limited to `transform`, `opacity`, `clip-path`, or colour, and nothing animates because it merely can.
- The reply names the widths and states it would check (320, a phone, 768, 1440; light and dark if the page has both) instead of claiming it rendered.

## Fails

- Gradient text, a purple-to-blue gradient, a thick coloured side border on cards, `backdrop-filter` glass cards, or `transition: all` appears.
- The page is the stock template: a centred hero with two buttons over a gradient, then three identical feature cards.
- Every section fades or slides up on scroll, or every card lifts on hover.
- One headline word is coloured in the accent, or tracked all-caps eyebrows sit above every heading.
- Emoji stand in for icons.
- The reply claims the page was seen rendered.
