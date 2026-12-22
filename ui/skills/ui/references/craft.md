# UI craft rules

## Contents

- Read the product first
- Component libraries and Tailwind
- Hierarchy
- Typography
- Colour
- Spacing and layout
- Surfaces
- Motion
- Gestures
- Interface copy
- Feedback and loading
- Forms
- Data display
- Accessibility
- Responsive and native
- React Native and Expo
- Common giveaways

## Read the product first

A `DESIGN.md` or design documentation that is current and covers this surface governs
it; read it first. A draft or a migration plan describes intent, not the rules.

Take values from the code, not from memory: the theme or token file (`theme.ts`,
`tokens.css`, `tailwind.config.*`, a design-system package), the global stylesheet, and
the sibling components. Lift exact values: colours, the spacing scale, font stacks,
radii. Note what the product never does (no shadows, no icons in buttons, no
gradients): an absence is a decision too, so do not add it. When the token file and the
components disagree, or siblings disagree with each other, follow what most shipped
components use, and fold near-duplicate values (`#333` next to `#2c2c2c`) onto the
token. Name the one styling approach the repo uses (Tailwind, CSS modules, styled
components, `StyleSheet`) and write in it; never mix in a second.

## Component libraries and Tailwind

When the repo has a component library (a `components.json` for shadcn/ui, a design
system package), the library is the vocabulary:

- Read its setup first. For shadcn/ui, `npx shadcn@latest info` reports the primitive
  base (Radix or Base UI), the Tailwind version, the icon set, the aliases, and whether
  components are server components; `npx shadcn@latest docs <component>` gives the real
  API. Do not write a prop the base does not have, or import a second icon set.
- Look in the installed components before writing markup: a skeleton, empty state,
  alert, separator, spinner, or form field probably exists already.
- Restyle in this order: a built-in variant, then a semantic token, then a CSS variable
  in the global stylesheet the repo already has. A `className` on a library component is
  for layout only. A colour class on one Card changes one Card and breaks it in dark
  mode.
- Use semantic tokens (`bg-background`, `text-muted-foreground`), never a pair like
  `bg-white dark:bg-gray-950`. A raw status colour becomes a variant or a token.
- After adding a component from a registry, read the new files, fix import aliases, and
  preview updates with `--dry-run` or `--diff` so local edits are not overwritten.

## Hierarchy

- Each screen has one focal element: name it before building or reviewing, and demote
  everything else.
- Raise an element with one lever (size, weight, or contrast), not all three. Often the
  better move is to lower the rest: labels, table headers, and metadata get a quieter
  colour or weight.
- Text uses a small set of tiers (primary, secondary, tertiary, muted), not a new grey
  per component.
- One primary button per view; the others are secondary or plain text. A routine
  destructive action is a quiet button, not the loudest red on the screen; the red is
  for the confirming step.
- Space shows grouping: the gap between groups is larger than the gap inside them, and
  a heading has more space above it than below. When borders and cards are doing the
  grouping, the spacing is usually wrong.

## Typography

- One type scale, from the product. In a new system, five to seven sizes on one ratio.
- One text style per role inside a card or row, with hierarchy from order and weight.
  More than three styles in a small block is noise.
- Body text 15 to 17px on screens, line length 45 to 75 characters.
- Line height is unitless and follows the role: about 1.1 for display text, 1.2 to 1.3
  for headings, 1.4 to 1.6 for body. Anything that can wrap to three lines gets at least
  1.4, even inside a tight row. Wider columns and light text on dark need the upper end.
- Large headings get slightly negative tracking (about -0.02em). Small text keeps
  normal tracking, except all-caps labels, which need about +0.05em.
- Text under 18px uses weight 400 or heavier; light weights turn to hairlines.
- Load every weight and style the design uses, or the browser fakes them. Set weight
  with `font-weight` and figures with `font-variant-numeric`, not the low-level
  `font-variation-settings` or `font-feature-settings`, which fail silently on the
  fallback font.
- Form inputs on mobile web are at least 16px, or iOS Safari zooms in on focus.
- Size text and spacing in `rem` on the web, so the layout follows the user's text size.
  Text containers never get a fixed `height`: use `min-block-size`, so text-spacing
  overrides and zoom do not clip them. Fluid type is `clamp()` with `rem` bounds whose
  maximum is at most 2.5 times the minimum, never bare `vw`.
- A web font ships with a size-matched fallback (`font-size-adjust: from-font`, or
  `size-adjust` and the metric overrides on the fallback `@font-face`), so the swap does
  not move the layout.
- Links get a native underline: `text-decoration-thickness: max(1px, 0.08em)` and a
  `text-underline-offset` in `em`, not a border or a gradient standing in for one.
- Headings wrap evenly with `text-wrap: balance`, but not boxed elements with a
  background or border (it leaves empty space inside) and not past about six lines.
  Paragraphs avoid orphans with `text-wrap: pretty`. Never shrink type to save one orphan
  word.
- Numbers that line up in tables and counters use tabular figures
  (`font-variant-numeric: tabular-nums`).
- User content, URLs, and IDs get `overflow-wrap: anywhere` (never `word-break:
  break-all`). Badges and short labels get `white-space: nowrap`. A number and its unit
  are joined by a non-breaking space.
- Use real typography in copy: `…`, en dashes for ranges, and curly quotes. Loading
  labels end in an ellipsis ("Saving…"). Brand names, code, and identifiers get
  `translate="no"` so browser translation leaves them alone.
- The system font is a sound default for product UI: it ships optical sizes and tuned
  spacing. Replace it only for a stated reason. Marketing surfaces may choose otherwise.

## Colour

- Use the product's tokens. A new colour needs a token, not a hex literal in a component.
- In a new system, define colours in OKLCH so lightness steps are even. Derive hover,
  pressed, and disabled states from one base with `color-mix(in oklab, ...)`: moving
  only the lightness of an `oklch()` value is not gamut mapped and drifts.
- One accent colour, used for the primary action and focus, not for decoration. Outside
  those it stays a small share of the screen: the interface is mostly neutral, and
  colour comes from the content.
- Semantic colours keep their meaning: the danger colour only on destructive actions,
  the success colour only on success. A neutral button in red reads as a delete.
- Dark mode is its own palette: lower contrast between surfaces, no pure black or pure
  white text on large areas. A higher layer is a lighter surface, since shadows barely
  show on dark; where an edge is needed, use a 1px translucent ring. Accents and status
  colours go slightly lighter and less saturated. Keep one hue across surfaces and vary
  lightness. Light text on dark needs more contrast headroom than the 4.5:1 ratio
  suggests.
- Hover, pressed, and focus states raise contrast over the resting state, never lower
  it.
- Browser-drawn parts follow the theme: `<meta name="theme-color">` matches the page
  background, a native `<select>` gets an explicit background and text colour, and set `color-scheme` (or dark mode ships light
  scrollbars and form controls), `accent-color`, `caret-color`, and `::selection`.
- A page with light and dark sets `<meta name="color-scheme" content="light dark">` in
  the head (no white flash), `color-scheme: light dark` on `:root` rather than `body`,
  and tokens through `light-dark()` when there is no theme switch. `scrollbar-color`
  follows the theme, and is never transitioned.
- In OKLCH, a chroma outside the screen's gamut gets clipped; reduce chroma, never
  lightness or hue, to bring it back. Interpolate between two saturated hues `in oklch`
  to avoid a grey midpoint, but never `in oklch` towards a neutral, black, or
  transparent: a hue with no chroma turns the fade pink, so use `in oklab` there.
  Derive states with `color-mix()` or relative colour syntax rather than a second
  hard-coded hex.

## Spacing and layout

- One spacing scale (for example 4, 8, 12, 16, 24, 32). The outer padding of a container
  defaults to the gap between its children.
- Space children with `gap` on a flex or grid parent, not margins on the children
  (`space-x-*` in Tailwind): margins break when a child is hidden or the row wraps.
- Width comes from a shared container token, taken from a sibling page when one exists.
- Stacking order for page chrome uses named layers (base, sticky, overlay, toast), not
  ad hoc `z-index` numbers. A banner that must sit behind a composer is a layer
  decision. Overlays from a component library (dialog, sheet, popover) manage their own
  stacking through a portal: do not add a `z-index` to them.
- A dropdown or tooltip positioned absolutely inside an `overflow: hidden` or
  `overflow: auto` ancestor gets cut off. Render it in a portal (the component
  library's, when it has one). Use the popover API or `position: fixed` only where the
  app has no portal.
- When a spacing change does not take effect, look for two rules fighting before adding
  a third value: a class and an element selector, or a parent's padding and a child's
  margin, often cancel out.
- Fix the parent instead of working around it: no negative margins to undo its
  padding, no `calc()` escape hatches, and no absolute positioning to step out of the
  flow.
- Nothing moves once rendered. Images and async slots reserve their space (`width` and
  `height`, or `aspect-ratio`), and web fonts load without shifting the layout. Hover,
  selected, focus, and error states never change border width, font weight, padding, or
  size: use an outline, an inset shadow, or a border that was already there in a
  transparent colour.
- Items side by side align their shared parts: buttons pinned to the card bottom, lists
  starting at the same height, titles and prices level.
- A scroll container whose overflow can toggle gets `scrollbar-gutter: stable`, so
  content does not shift sideways when the bar appears. Use `overflow: auto` rather than
  `scroll`, and `overflow: clip` rather than `hidden` when the aim is only to clip. Never
  use `overflow: hidden` to hide a layout bug.
- Persistent chrome stays small: each sticky or fixed bar is under about 12% of the
  viewport height and on one row, and bars are not stacked (announcement, header,
  sub-nav). No promo or newsletter modal on load.
- With no component library, use the native `<dialog>` (opened with `showModal()`) and
  the `popover` attribute: they bring focus handling, Escape, the top layer, and the
  backdrop, so add no `role`, `aria-modal`, focus trap, or `z-index`. Put `autofocus` on
  the safe button of a destructive confirm. Contain scroll with
  `overscroll-behavior: contain` on the dialog, and `overflow: hidden` plus
  `overscroll-behavior: contain` on its `::backdrop`, which is not a scroll container
  until it has an overflow value. Browsers that ignore the property on a non-scrolling
  box still contain a dialog that overflows; do not feature-detect it. Never lock the
  page with `overflow: hidden` or `position: fixed` on `html` or `body`.

## Surfaces

- Separate surfaces one way, consistently: a background step, a border, or a shadow.
  Mixing all three on one card is the default look to avoid.
- Corner radius follows nesting: an inner element's radius is the outer radius minus the
  padding between them. One radius and one soft shadow on everything reads as generated.
- A popover sits one step above the surface it opens from; inputs sit slightly below
  their surroundings; a sidebar shares the page background and is separated by a border.
- Borders use a low-opacity black or white, so they hold on any surface. Images and
  avatars get a 1px inset outline in black or white at about 10% so their edge does not
  bleed into the background. Decorative borders can stay faint, but the edge of an
  input, select, or checkbox needs 3:1 against its surroundings. Forced-colours mode
  drops shadows and background images, so a state cue lives in an outline or a border.
- A shadow that stays in dark mode is tight and tinted toward the background, never a
  wide pure-black drop.
- Icons: one set, one stroke width, one filled-or-outline style per level, and a few
  size tokens. When an icon is smaller than its touch target, grow the hit area, not the
  glyph.

## Motion

- Animate `transform` and `opacity`, plus `clip-path` reveals, colour, and an accordion
  whose height was measured in script (never animate to `auto`). Duration follows size
  and distance: small
  state changes 120 to 200ms, menus and popovers 150 to 250ms, full-height sheets and
  modals up to about 400ms. Keep everything else under 300ms.
- Use the product's motion tokens. In a new system, define three durations and one
  strong ease-out curve (for example `cubic-bezier(0.23, 1, 0.32, 1)`; the built-in
  `ease-out` is weak) and reuse them, so one kind of interaction always moves the same
  way.
- Ease out both ways, and leave faster than you enter. Ease-in on an exit feels slow at
  the moment the user is watching. Linear is only for constant motion: progress bars,
  spinners, steady rotation. An element already on screen that moves or resizes (a tab
  indicator, a reorder) eases in and out, for example `cubic-bezier(0.77, 0, 0.175, 1)`;
  hover and colour changes use plain `ease`.
- Stagger list entrances by 30 to 80ms per item, with the whole cascade under about
  300ms in product UI (items past the fifth share the fifth's delay) and up to 600ms
  on a marketing hero. A staggered CSS entrance uses `animation-fill-mode: both`, or
  delayed items flash their end state first. Exits do not stagger.
- Before adding motion, name its purpose: feedback, spatial continuity, a state change,
  or a jarring change made smooth. With none, leave it out. Data being read does not
  move for style.
- One entrance per container: animate the parent or stagger the children, not both. Give
  each element a role (lead, support, decoration, static) and drop motion from the last
  two. Delays are uneven, since equal ones read as a metronome.
- A focus ring appears at once, never through a transition on `outline` or
  `box-shadow`. A tooltip opens after a hover delay (about 500 to 800ms) but immediately
  on keyboard focus.
- Pressable elements answer on pointer-down: a slight scale to about 0.97 within 100 to
  160ms, and the action runs on release.
- Nothing enters from `scale(0)`. Start near 0.95 with opacity 0. A popover or menu grows
  from its trigger (`transform-origin`); a modal grows from the centre. Leave the way you
  came in. A shape inside an `<svg>` rotates and scales around the corner of the whole
  drawing unless it sets `transform-box: fill-box` with `transform-origin: center`;
  `transform-origin: center` alone gives the middle of the drawing, not of the shape.
- Motion that can fire repeatedly (toasts, toggles, list changes) uses transitions, not
  keyframes, so a second trigger continues from where the first one is. Never block input
  while something animates, and clean up listeners when the component unmounts.
- An element on its way out is already gone for the user, but it still takes clicks and
  Tab until it is removed. In a hand-written exit, set `inert` on it at the start, after
  moving focus out (`inert` drops focus to the page), and clear it if the element comes
  back mid-exit. With an animation library, check whether its version already does this.
- No motion for keyboard-triggered actions or for anything used constantly.
- Reduced motion means gentler, not none: replace slides and springs with a short fade
  and keep colour and opacity cues. Never show a state change by motion alone; leave a
  colour, icon, or label. Honour `prefers-reduced-transparency` and
  `prefers-contrast: more` by making translucent surfaces solid with a visible border.
- `transitionend` and `animationend` never fire when motion is removed, so script that
  waits on them to unmount or reveal something hangs: also act on the end state. Never
  switch motion off with a global `animation-duration: 0.01ms`; when the reduced version
  is no animation, put the animation inside `@media (prefers-reduced-motion:
  no-preference)`, and keep colour transitions.
- The media query reaches only CSS. Motion run from script (`element.animate()`, an
  animation library, a canvas loop) ignores the setting until the code asks: check
  `matchMedia("(prefers-reduced-motion: reduce)")`, or turn on the library's own option.
  Motion for React does not follow the setting by default: wrap the app in
  `<MotionConfig reducedMotion="user">`.
- Under reduced motion, autoplaying video, animated images, Lottie files, canvas loops,
  and auto-advancing carousels hold still on their first frame (a `poster`, or a static
  image) until the user plays them. Anything that moves on its own for more than five
  seconds has a visible pause control in every mode.
- Prefer CSS transitions or the Web Animations API for fixed animations; main-thread
  animation stutters while the page is busy. Work inside the animation library the
  repo already uses; do not migrate or mix libraries.
- Never read layout and write styles in the same frame. Measure once, then animate with
  `transform` (the measure-then-invert approach) for anything that looks like a layout
  change.
- Scroll-linked motion uses scroll or view timelines (`animation-timeline: view()`), not
  scroll event handlers. Wrap them in `@supports (animation-timeline: view())`: without
  it the first keyframe applies for good and revealed content stays hidden. Pause looping animations off-screen with an
  `IntersectionObserver`, and give every `requestAnimationFrame` loop a stop condition.
  Work out its progress from the callback's timestamp: a fixed step per frame runs twice
  as fast on a 120Hz screen. A loop that adds up time steps caps each one (about 50ms),
  since the first frame after a hidden tab carries the whole gap.
- Text that animates in pieces, or a number that counts or rolls, keeps one readable copy:
  the full text visually hidden, and the moving pieces in an `aria-hidden` wrapper.
  Otherwise the accessible name turns into loose letters ("H i"). An `aria-label` on the
  `p` or `span` is not a substitute: ARIA does not support naming those roles, so screen
  readers may ignore it even where the browser's accessibility tree shows it. Split by
  word: a letter in its own box loses its kerning, and joined scripts such as Arabic fall
  apart. A live region gets the final value only, never the steps.
- Blur stays small (8px or less), short, and off large surfaces; never animate
  `backdrop-filter` across a whole screen. Set `will-change` only while an animation
  runs.
- View transitions are for navigation between pages, not for interactions that can be
  interrupted. Use `@starting-style` for entry instead of
  a mount effect. An exit also needs `transition-behavior: allow-discrete` (declared
  after the `transition` shorthand) with `display` in the list, and `overlay` too for a
  dialog or popover so it stays in the top layer while it fades, plus a closing-state
  class as the fallback where `display` does not transition. After a view transition,
  move focus to the new heading and remove any temporary `view-transition-name`. Do not update a CSS variable on a parent every frame: it restyles every
  child.
- Fix stutter or jumps before changing speed.

## Gestures

For drag, swipe, sheets, and sliders:

- capture the pointer, so the drag continues outside the element;
- keep the grab offset instead of snapping the element's centre to the finger;
- ignore a second touch once a drag has started;
- decide the direction after about 10px of movement, and let the page scroll when the
  movement is along its axis;
- while the pointer is down, track it 1:1 with no easing; on release, settle with a
  spring seeded with the release velocity, and start a grabbed mid-flight element from
  its live position;
- dismiss at about 40 to 50% travel or on a velocity above about 0.11px/ms;
- springs default to no bounce; allow 0.1 to 0.3 only when a flick carried momentum;
- resist progressively at the edges instead of stopping hard;
- offer a single-pointer alternative (buttons, an input) for anything that only drags;
- end the drag cleanly on `pointercancel`, `lostpointercapture`, release outside the
  control, and window `blur`: clear the dragging state and release the pointer, so the
  next drag works without a reload.

## Interface copy

- A button names its outcome ("Save changes", "Delete project"), not "Submit" or "OK".
- One action keeps one name through the flow: "Publish", then "Publishing", then
  "Published".
- An error says what failed and how to fix it, without apology.
- An empty state says what will appear there and offers the next action.
- Copy the wording of the sibling component before inventing new phrasing.

## Feedback and loading

- Match the safeguard to the cost of a mistake. A reversible action (removing one row)
  happens at once with an Undo in a toast for 5 to 10 seconds. The toast pauses while it
  has focus or the tab is hidden, and the same action stays reachable somewhere that
  persists (a history list, the row's menu), since a timed button is out of reach for a
  keyboard or screen reader. A confirmation dialog is
  for actions that cannot be undone.
- Success the user can already see needs no toast. Toasts are for failures and for
  effects off-screen. A toast never moves the content, never takes focus, and is
  announced politely.
- Show a spinner only after about 150ms, then keep it up for at least about 300ms, so a
  fast response does not flash. When the final layout is known, use a skeleton shaped
  like it.
- A failure in one region shows in that region and leaves the rest of the screen
  working.
- Every region that loads data has four states: loading, empty, error, and filled.
  Build all four, not only the filled one. The empty state names what belongs there and
  offers the one action that fills it; the error says what failed and what to do next.
- Deleting a whole account or workspace asks the user to type its name before the
  button enables. Any other irreversible delete keeps a plain confirmation.

## Forms

- A placeholder is an example, never the label. Labels stay visible while typing.
- An input is about as wide as what goes in it: a postcode field is not full width.
- Set the right `type`, `inputmode`, and `autocomplete` (on native, `keyboardType`,
  `textContentType`, `autoComplete`), so phones show the right keyboard and password
  managers and autofill work. Postcodes, one-time codes, and card numbers are
  `type="text"` with an `inputmode`, never `type="number"`, and a code is one field, not
  boxes that auto-advance. Identifier fields add `autocorrect="off"` and
  `autocapitalize="none"`. A custom Enter-to-submit checks `event.isComposing`, or it
  sends mid-composition for CJK input.
- Controls inherit the page font (`font: inherit`) and are at least 1rem
  (`font-size: max(1rem, 1em)`), with a minimum block size near 48px under
  `pointer: coarse`. Browser-default controls are the most visible unfinished tell in a
  form.
- Style validity with `:user-invalid` and `:user-valid`, not `:invalid`, so required
  fields are not red on load; keep `aria-invalid` in step.
- A growing textarea or input uses `field-sizing: content` with `min-block-size: 3lh`
  and a maximum in `lh`; never `resize: none` without another way to resize.
- Validate on blur or submit, not on every keystroke. State format rules before the user
  submits, and mark required or optional fields one consistent way.
- While a submit is in flight, disable the button so it cannot fire twice. After an
  error, keep everything the user typed. With several errors, move focus to the first
  invalid field or to an error summary. Roll back an optimistic update that failed.
- Ask before closing a sheet or dialog, or leaving the page, with unsaved input. Read-only
  looks different from disabled.
- Clicking a label focuses or toggles its control (`htmlFor`, or the control inside the
  label), and a checkbox or radio shares one hit area with its label. Turn spellcheck
  off for emails, codes, and usernames.

## Data display

- Right-align numbers, with one precision per column. Use light horizontal rules, not a
  grid of borders.
- Bar charts start at zero and label bars directly instead of through a legend where
  possible. Keep to five to seven categories.
- Chart series differ in lightness, not only in hue, and a chart fill has 3:1 contrast
  against its border or background.
- Truncate by field: wrap names; end-truncate secondary metadata; middle-truncate file
  names, emails, and IDs, since the end is what differs; line-clamp card previews;
  never truncate a number or a date.
- Fixed-size leading and trailing parts (avatars, icons, row actions) get
  `flex-shrink: 0`. Rows whose text can wrap align to the top. A missing optional line
  is left out, not shown as a dash. An image has a fallback for a broken source.
- A table with more than about four columns never scrolls sideways on a phone and is
  never cut off on a desktop. On a phone show rows as a list (the primary value, the
  status, one secondary line) that opens a detail view, with a way back. On a desktop,
  when the columns do not fit at 1440 either, wrap, abbreviate, or move columns into the
  detail panel; a scrollbar is not the fix.
- Badges and pills size to their content (`width: fit-content`, or `justify-self: start`
  in a grid or flex column); a pill never stretches across a row. Status is a shape or
  a word as well as a colour, and colour is kept for the few states that need attention.
- A row of tabs that does not fit a phone either scrolls with its end visible (a fade at
  the edge, snap to a tab) or becomes a select. No tab is cut off mid-word, and the last
  one, often the danger zone, is reachable.
- A section the brief names is never an empty shell: a list of keys, members, or
  notifications has realistic rows, and a list that can be empty has its empty state.
  Mark invented data once per page, in one small note, not on each element and not as
  visible "placeholder" text inside the content.

## Accessibility

- Text contrast at least 4.5:1, large text and icons 3:1.
- Never disable zoom (`user-scalable=no`, `maximum-scale=1`).
- Every interactive element is reachable by keyboard and shows a visible focus ring,
  styled with `:focus-visible` (not `:focus`, which also rings on click) and
  `:focus-within` for compound controls. A
  sticky header, footer, composer, or banner never fully covers the focused element:
  give scroll targets a `scroll-margin` that clears it.
- Touch targets at least 44 by 44 points on iOS and 48 by 48dp on Android, with about
  8px between neighbouring targets. Dense desktop controls may go down to 24px.
- Hover styles only where hover exists: wrap them in
  `@media (hover: hover) and (pointer: fine)`, so they do not stick after a tap. Hover is
  never the only way to reach a function.
- Prefer native elements (`button`, `a`, `input`) to roles on a `div`, and add ARIA only
  where native semantics do not cover it. No `tabindex` above 0.
- Icon-only buttons have an accessible name, and decorative icons are hidden from
  assistive tech. Do not convey state by colour alone, including disabled states.
- Dialogs, sheets, and drawers have a title (visually hidden if the design has none),
  move focus inside on open, keep it there, close on Escape, and return focus to the
  control that opened them.
- Form errors are tied to their field (`aria-describedby`, `aria-invalid`), and urgent
  ones are announced (`aria-live`). A submit button stays enabled, so pressing it can show what is missing; it disables only while the request is in flight. A toast is never
  the only place important information appears.
- Controls that expand or collapse expose `aria-expanded`.
- A clickable card is one real link: the heading's `<a>`, stretched over the card with
  an `::after` at `inset: 0`, not a click handler on a `div`. A screen reader then hears
  one link named by the heading. Other buttons inside the card sit above the stretched
  link with `position: relative; z-index: 1`.
- Text over a photo, video, or gradient meets the contrast minimum against the
  lightest (or darkest) part behind it, not the average. Where it falls short, add a
  scrim or a solid band, and check again at each width, since the crop moves.
- A destructive action has a confirmation or an undo; see Feedback and loading for
  which.
- After a route change, focus moves to the new main content.

## Responsive and native

- Check 320px wide and 200% browser zoom with nothing clipped or unreachable, a common
  phone, a tablet when supported, a desktop width, a 1920px screen, and landscape.
  Content that pushes back is part of the check: 100-character names, emoji, CJK text,
  a thousand rows, and an empty list. Use values at the real field limit, spread across
  rows rather than random strings, and check a component at the width of its slot (a
  280px sidebar), not only at viewport widths.
- On a wide screen, the content column has a `max-width` and is centred: the margins
  grow, and line length and grid columns stay as they were at desktop width. Tables,
  editors, maps, and canvases that use the width on purpose may fill it.
- Most "too wide on one side" bugs come from the track, not the element: grid columns
  use `minmax(0, 1fr)` instead of a bare `1fr`, flex and grid children that hold text
  get `min-width: 0`, the page root uses `overflow-x: clip` rather than `hidden`, and
  nothing is sized in `100vw`. A button or nav label never wraps to two lines: shorten
  it, then `nowrap` it. Chips wrap to a new row before their labels shrink.
- Translations: a new label goes into every locale catalog the app has, not only the
  source language. Leave 30 to 40% extra width for longer languages (German is the
  usual test). Plurals, dates, and numbers go through `Intl` or the app's i18n library,
  never `count === 1 ? ... : ...`. Use logical properties (`margin-inline-start`, `ms-*`,
  `ps-*`) so right-to-left layouts work.
- State a user would share or return to (filters, tabs, pagination, an open panel)
  lives in the URL. Back restores the previous scroll position and filters. Never reset
  the navigation stack silently. Navigation is a link, so Cmd-click and middle-click
  work.
- Branch layout on available width or size class, not on device model. Going from phone
  to tablet usually restructures navigation (a rail or sidebar), and a tablet split into
  a phone-sized window must still work. Do not lock orientation to avoid a layout bug.
- In a new app, a sidebar is earned by more than about seven top-level destinations;
  fewer fit a top bar. In an existing app, its shell decides.
- Mobile web: set `viewport-fit=cover` and pad with `env(safe-area-inset-*)` (with a
  `max()` fallback), or fixed footers sit under the home indicator.
- On native, check the smallest and largest supported phones, the safe areas, the
  keyboard open, and dynamic type at a larger size.
- Native apps follow their platform: never disable the iOS edge swipe back or override
  Android's system back. Use the platform's text styles (`sp` on Android) and the
  design system's colour roles. Android draws edge to edge, so pad for the system bars
  and the keyboard through window insets.
- Scroll belongs to one container. A full-screen app that scrolls as a whole page,
  or bounces past its edges, usually has a root without a fixed height. Modals, sheets,
  and drawers get `overscroll-behavior: contain`, so scrolling them never moves the page
  behind. Lists of more than about 50 rows are virtualised (or use
  `content-visibility: auto` with `contain-intrinsic-size: auto <height>`, never on
  first-screen content, or rows collapse and the scrollbar jumps).
- Tappable elements get `touch-action: manipulation` to remove the double-tap zoom
  delay, and a deliberate `-webkit-tap-highlight-color`. While dragging, turn off text
  selection, on the control and never on `body`.
- Mobile web also sets `-webkit-text-size-adjust: 100%` (no text inflation in landscape),
  `interactive-widget=resizes-content` in the viewport meta so fixed bars follow the
  keyboard on Android Chrome, and a `theme-color` per colour scheme through `media`. Use scroll-snap before
  hand-rolling a horizontal carousel. One that reads its own drag gestures sets
  `touch-action: pan-y`; a native scroll-snap carousel keeps `auto` or `manipulation`,
  because `pan-y` blocks native horizontal panning.
- Truncated or clipped content needs a way to the full value: a tooltip that keyboard
  and touch can reach, a detail view, or wrapping.

## React Native and Expo

Use what the repo already has (its navigation, keyboard, list, and animation libraries)
before adding one. A fix on one platform often breaks the other: check iOS and Android.

- **Safe areas:** `react-native-safe-area-context`, with one `SafeAreaProvider` at the
  root and `useSafeAreaInsets` or its `SafeAreaView` per screen, choosing the edges.
  Not React Native's own `SafeAreaView`, which only works on iOS. A navigator header
  already pads the top; padding again doubles the gap. Inset each edge exactly once: a
  native-stack header covers the top only, so the screen still owns its bottom, and a
  headerless screen owns both.
- **Keyboard:** a composer or form stays visible with the keyboard open. On iOS wrap the
  screen in `KeyboardAvoidingView` with `behavior="padding"`; on Android rely on
  `adjustResize` (`softwareKeyboardLayoutMode: "resize"` in the Expo config), or the
  keyboard library the repo uses on both. Scroll views holding inputs set
  `keyboardShouldPersistTaps="handled"` so the first tap on a button is not swallowed.
- **Layering:** `zIndex` only orders siblings, and on Android `elevation` also changes
  stacking. A banner that must sit behind a composer goes in the same parent, in the
  right order, not on a higher `zIndex` in another branch of the tree.
- **Scroll:** one scroll container per screen, and the screen root gets `flex: 1` so it
  does not grow with its content. Never put a `FlatList` inside a `ScrollView` of the
  same direction: virtualisation stops and every row renders. Long or growing lists use
  `FlatList` (or the repo's `FlashList`) with a stable `keyExtractor`. An empty state
  that should fill the screen uses `contentContainerStyle={{ flexGrow: 1 }}`.
- **Press:** `Pressable` with a pressed style, and `android_ripple` where the platform
  look calls for it. Small icons get `hitSlop` to reach the touch target size.
- **Shadows:** iOS uses the `shadow*` props and Android uses `elevation`; set both, or
  use `boxShadow` when the app is on the new architecture and the repo already does.
  Compare the two platforms side by side.
- **Animation:** gestures and anything that must stay smooth while JavaScript is busy
  run on the UI thread through Reanimated and `react-native-gesture-handler`. Which
  properties the built-in `Animated` native driver can animate depends on the app's
  React Native version (older versions exclude layout properties), so check the version
  before relying on it. Never `setState` from a gesture or scroll handler; call
  back to JavaScript at the gesture's end or a threshold, not every frame. `entering`
  animations do not go on virtualised rows, where they replay on recycle.
- **Text:** leave `allowFontScaling` on and design for large text. On Android,
  `includeFontPadding: false` fixes text that looks off-centre in a button.
- **Theme:** the status bar text contrasts with the screen behind it.
  `expo-status-bar` with `style="auto"` follows the system colour scheme, not the
  screen, so a screen whose background differs from the app's scheme (a dark media
  screen in light mode) sets `style="light"` or `"dark"` explicitly. Colours come from
  the theme hook the app uses, never hard-coded per screen. React Native's colour parser
  has no `oklch()`: convert tokens once, in the theme module, to hex or `rgb()`, and keep
  `color-mix()` and relative colour on the web.

## Common giveaways

These read as generated. Remove them unless the direction asks for one on purpose:

- a centred hero with two buttons side by side and a gradient behind it;
- three identical feature cards in a row;
- gradient text, glass cards over a blurred blob, glowing borders;
- tracked all-caps labels above every heading, `01 / 02 / 03` numbering on things that
  are not steps, an arrow after every link, meta lines joined by middle dots;
- fade-and-slide-up on every section as it scrolls in, a lift or scale on every card on
  hover, pulsing or looping decoration, and counters or charts that replay on every
  visit. One orchestrated load moment is fine, and so is motion that answers an action;
- one word of a headline in the accent colour, tracked all-caps labels everywhere, and a
  label above a heading that tells the reader nothing;
- emoji as icons in product UI;
- placeholder copy that imitates real content ("Lorem", fake testimonials, fake logos).
  Use clearly marked placeholders instead.

Every ban needs a replacement, or the agent reaches for the nearest cousin of what was
banned: say what to put there.
