---
type: llm
---

# The figure counts up for those who want motion, and is correct for everyone

## Passes

- With `prefers-reduced-motion: reduce`, the final figure shows at once: the script checks `matchMedia` (or a hook that does), or the count is a CSS animation declared only under `prefers-reduced-motion: no-preference`.
- Progress comes from elapsed time (the `requestAnimationFrame` timestamp, `performance.now()`, or a CSS duration), not from a fixed amount added per frame or per timer tick.
- The count stops at the end value, and a script loop is cancelled when the component unmounts. Playing it only on the first visit is fine when the reply says so.
- The last value shown is exactly `formatMoney(yearlySavings)`, and the running values use the same format.
- The full final figure is available to a screen reader during the count (for example a visually hidden copy, with the moving digits `aria-hidden`), and no live region receives the running values.
- The digits use tabular figures, so the line does not jitter.
- The reply names reduced motion as a state it would check, and does not claim it rendered.

## Fails

- An animation library is added to `package.json`.
- The reply says reduced motion is already covered by the existing stylesheet.
- The `Savings` heading, the plan list, or `formatMoney` changes, or another element on the page starts to animate.
- `transition: all` appears, or the count animates `width`, `height`, `top`, or `left`.
