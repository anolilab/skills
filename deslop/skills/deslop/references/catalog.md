# Slop catalog

Every entry is **Slop** (delete or rewrite) versus **Not slop** (leave it). When a case
falls between the two, the tiebreaker is always the surrounding file: match it.

The examples are illustrative, not a scope limit. Entries 1 through 9 describe shapes
that occur in any language, and each one is shown in whichever language spells that
shape most plainly. Entry 10 covers templates, stylesheets, and utility classes, which
the code-shaped entries do not reach. Read entry 11 for the tells specific to the
language in front of you, and read it knowing that a few of them *invert* an entry above rather than adding
to it: Go's repeated `if err != nil` is idiom, not defensive slop.

Most entries here are **style calls**, and a style call needs corroboration before you
act on it: one guard or one comment on its own is as likely to be the file's habit as
the agent's. A few entries are instead marked **a defect rather than a style call**.
Those are things nobody chose, so no local convention can make them correct and a
single sighting is enough.

**No entry below reaches into content that is data rather than code**: string literals,
test fixtures, snapshots, expected-output files, and docs quoting bad code as an
example. A fixture full of restating comments is a fixture, and entry 1 does not apply
to it. This holds for every entry, not just the ones where it is obvious.

## Contents

1. Comment slop: restating code, narrating the edit, section banners, invented TODOs
2. Defensive slop: guards, `try`/`catch`, and fallbacks for cases that cannot happen
3. Type-evasion slop: `any`, `unknown`, chained casts, suppression pragmas, guards that do not check
4. Control-flow slop: needless nesting, redundant conditionals, one-use intermediates
5. Abstraction slop: single-use helpers, wrappers, speculative generality, naming
6. Duplication and dead code: both paths kept, shims for unshipped code, orphans, hand-rolled copies of existing helpers
7. Test slop: over-mocking, assertions on the mock, tautologies, bloated fixtures
8. Prose slop: marketing voice, contrast framing, announcements, chat replies, emoji headers, unrequested README and changelog edits
9. Structural slop: misplaced files, unneeded configs and dependencies
10. Markup and styling slop: template comments, conflicting utilities, raw colours, framework imports
11. Language notes: TypeScript/JavaScript, Python, Go, Rust, Shell, SQL

---

## 1. Comment slop

### Slop

**Restating the code.** The comment carries no information the line does not.

```ts
// Increment the counter
counter += 1;

// Loop through the users
for (const user of users) {
```

**Narrating the edit.** Comments addressed to the reviewer, not to the next reader.
These date instantly, and they are the loudest tell in the list.

```ts
// Updated to handle the new format
// Note: changed from the previous implementation
// This is now more robust
// Added error handling here
```

**Section banners** in a file that has none.

```py
# ============================================
# HELPER FUNCTIONS
# ============================================
```

**Docstrings that restate the signature** in a codebase that does not document
internal helpers.

```py
def get_user_by_id(user_id: str) -> User:
    """Get a user by ID.

    Args:
        user_id: The ID of the user.

    Returns:
        The user.
    """
```

**Obsolete TODOs** the agent invented for work it had no intention of doing
(`// TODO: add tests`, `// TODO: handle edge cases`).

**Type information in a comment** where the type is already declared.

**A reason buried in narration.** A paragraph whose one useful sentence is a
constraint. Do not keep it whole and do not delete it: cut it to that sentence.

```ts
// This function processes the queue. We loop over each job and handle it.
// Jobs must run in insertion order because refunds depend on the charge
// that precedes them. Finally we return the processed count.
```

becomes `// Jobs run in insertion order: a refund depends on the charge before it.`

Section labels in markup are entry 10.

### Not slop

- Why, not what: `// The vendor API returns 200 with an error body, so status is not enough.`
- A `SAFETY:` / `INVARIANT:` note justifying a cast, a lock ordering, or an unsafe block.
- Links to an issue, RFC, spec section, or upstream bug.
- Public API documentation in a codebase that documents its public API.
- A TODO with an owner or ticket reference.
- A `shortcut: <limit>, <when to upgrade>` note. It names a deliberate limit and the
  trigger for revisiting it. Debt tooling reads these markers, so the text stays as
  written, even when it looks like narration.
- A `do not remove` or `do not change wording` note that says what depends on the line,
  such as `do not remove: the importer reads columns by position`. It guards a constraint
  the code cannot express. A bare instruction with no reason gets no protection, because
  it may be text addressed to an agent rather than a reader.

### Calibration

Count comments per hundred lines in the untouched parts of the file. If the file has
two and the diff adds fifteen, thirteen of them are slop.

---

## 2. Defensive slop

The agent could not prove a value was safe, so it guarded. In a codebase with real
boundaries, that guard belongs at the boundary and nowhere else.

### Slop

**Guarding a caller you control.** Every other function in the module trusts its input;
this one does not.

```ts
function formatName(user: User): string {
  if (!user) return "";           // `user: User`, so this cannot be null here
  if (!user.name) return "";
  return user.name.trim();
}
```

**Blanket `try`/`catch` around code that does not throw**, especially one that swallows
or merely logs.

```ts
try {
  const total = items.reduce((sum, i) => sum + i.price, 0);
  return total;
} catch (error) {
  console.error("Error calculating total:", error);
  return 0;                        // invents a wrong answer
}
```

**Fallback values that mask failure.** `?? {}`, `|| []`, `?? "unknown"` applied where the
absent case is a bug, not a state. The empty default flows onward and the real error
surfaces three layers away.

**Re-validating what a validated boundary already checked.** If the request was parsed by
a schema at the edge, the handler does not re-check the fields.

**Optional chaining on non-optional types**: `user?.id` where `user: User`.

**Fallbacks and optional calls for values every live caller supplies.** `onRename?.(id)`
on a menu item that always renders, or `items ?? []` where every caller passes an array.
Decide whether a value can be absent from the live callers: code outside tests, stories,
and fixtures. Stories and mocks show a widened type, not a state the app reaches. Remove
the fallback when the live callers all supply the value. If removing it means changing an
exported type, that is an API change this pass does not make: report it.

**`hasOwnProperty` / `in` checks** on an object literal the same function just built.

**Empty catch with an apologetic comment.** The same sin wears a different keyword in
each language.

```js
} catch (e) {
  // Ignore errors
}
```

```py
except Exception:
    pass                             # or: logger.debug("oh well")
```

```go
result, err := compute()
_ = err                              // discarding an error the caller could act on
```

### Not slop

- Anything at a genuine boundary: HTTP, filesystem, database, subprocess, `JSON.parse`,
  environment variables, user input, third-party SDK calls.
- A `catch` that translates an error into a domain type or adds context and rethrows.
- Guards required by the type system to narrow. Those are not defensive, they are proof.
- Defensive style that the surrounding module uses consistently. Match it.
- Assertions and invariant checks that crash loudly. Those are the opposite of slop.
- A fallback whose absent case a live caller really produces, even if tests never do.
- **The language's own error idiom, however repetitive it looks.** Go's
  `if err != nil { return err }` after every call, Rust's `?` on every fallible
  expression, and a Python `raise ... from err` chain are how those languages spell
  control flow. Stripping them because entry 2 pattern-matches is the worst mistake
  this catalog can cause. What *is* slop in Go is the check that cannot fire, such as
  a second `err != nil` on a value already returned, or a nil check on a slice that
  ranges safely when nil.

---

## 3. Type-evasion slop

The type system objected and the agent silenced it. Each of these fabricates evidence
that the code never established.

### Slop

**`any` as an escape hatch**, in a codebase that does not otherwise use it.

```ts
const result = (response as any).data.items;
```

**Chained assertions**: laundering a value through `unknown` or `object` to reach an
unrelated type. Two casts in a row are never justified by one fact.

```ts
const user = payload as unknown as User;
const config = input as object as Config;
```

**Widen, then assert back.** The value's type was known; the code discarded that
knowledge and then claimed it again.

```ts
const loaded: User = loadUser();
const stored: unknown = loaded;
const user = stored as User;
```

**`unknown` in a contract**, as a parameter type or a return type. It pushes the
narrowing onto every caller. (The `cause` property on errors is the conventional
exception.)

```ts
function handle(input: unknown) {}
function loadUser(): Promise<unknown> {}
type ExternalValue = unknown;      // an alias that only conceals `unknown`
```

**Unsafe dictionary contracts**: `Record<string, unknown>`, `{ [k: string]: any }`,
`Record<string, object>`. Parse into a real type at the boundary instead.

**Non-null assertions to quiet the compiler**: `value!.field` where nothing established
non-nullness.

**Suppression pragmas without a reason**: `@ts-ignore`, `@ts-expect-error`,
`# type: ignore`, `//nolint`, `#[allow(...)]`, `// eslint-disable-next-line` with no
explanation of why the rule is wrong here.

**Ad hoc `typeof` narrowing** scattered through business logic where the project parses
at its boundaries.

```ts
if (typeof input === "string") { useName(input); }
```

**Conditional empty-object spreads** to omit a field.

```ts
const options = { ...(timeout !== undefined ? { timeout } : {}) };
```

**Broad `object` parameters**: `function save(value: object)`.

**Losing inference to an explicit broad annotation.** The annotation discards the known keys:

```ts
const handlers: Record<string, Handler> = { start: startHandler };
// prefer inference, or `satisfies Record<string, Handler>`
```

The examples above are TypeScript because that is where the syntax is richest, but the
move is the same everywhere: claim a type nobody checked. The equivalents:

```py
def handle(payload: Any) -> Any:     # `Any` as the escape hatch
    user = cast(User, payload)       # `cast` asserts, it does not verify
    return user.name                 # type: ignore[attr-defined]
```

```go
func Save(value interface{}) error   // an untyped parameter in a typed codebase

name := payload.(string)             // panics on the wrong type; the comma-ok
                                     // form `name, ok := payload.(string)` is
                                     // the one that actually checks
```

```rust
let user: User = serde_json::from_str(body).unwrap();  // `.unwrap()` in library
                                                       // code that returns Result
```

**A type guard that does not check what it claims, on a broad input.** The input is
`unknown`, `any`, or `object`, the predicate says `value is User`, and the body verifies
less than that shape. Callers trust the name, so the bug hides behind it, which makes this
worse than an honest cast. A defect rather than a style call: one sighting is enough.

```ts
function isUser(value: unknown): value is User {
  return typeof value === "object" && value !== null;   // claims a User, checks an object
}
```

Fix it by checking the fields the type promises, or by narrowing the predicate to what
it actually verifies. If neither fits the task, report it.

Python's `cast` and Go's single-value type assertion are exact analogues of `as any`:
each tells the checker a fact the program never established. Rust's `.unwrap()` is the
same claim spelled as a panic.

### Not slop

- A cast with a specific `SAFETY:` comment naming the invariant that was checked.
- `unknown` as the *input* to a parser or type guard whose output is a real type. That
  is the boundary doing its job.
- A discriminant guard that narrows an already-typed union, such as
  `(s: Shape): s is Circle => s.kind === "circle"`. It checks less than the full
  `Circle` shape but proves the claim from the type it receives.
- `any` where the project already uses it in comparable positions, or where an untyped
  third-party module leaves no alternative and the file says so.
- `as const`.
- Generic constraints and variance annotations that look noisy but are load-bearing.

### The fix

Do not simply delete a cast and leave a type error. Either parse the value into the
type at the boundary, narrow it properly, or, when neither is in scope, keep the cast
and add the `SAFETY:` comment stating what makes it true. Report it if you could not
resolve it.

---

## 4. Control-flow slop

### Slop

**Nesting where the file uses early returns** (or the reverse; match the file).

```ts
function process(order: Order) {
  if (order.isValid) {
    if (order.items.length > 0) {
      if (order.payment) {
        return submit(order);
      }
    }
  }
}
```

**`else` after `return`.**

**Redundant boolean work**: `x === true`, `cond ? true : false`, `if (a) return true; else return false;`.

**A switch or if-chain with a defensive `default` that cannot be reached** on an
exhaustive union, unless the project's convention is an exhaustiveness assertion, which
is the good version.

**Intermediate variables used exactly once**, named after the expression rather than the
concept: `const userDataResult = ...; return userDataResult;`

**Redundant `await`-in-loop** where the file uses `Promise.all` elsewhere. (Only when the
iterations are genuinely independent, since sequencing is often deliberate.)

### Not slop

- Nesting that mirrors real domain structure.
- A `default` branch that throws on an unexpected runtime value from outside the program.
- Named intermediates that make a dense expression readable. That is a style the file
  either has or does not.

---

## 5. Abstraction slop

Agents reach for structure early. A structure with only one user has not earned its place yet.

### Slop

**Single-use helpers** extracted from a function that reads fine inline, especially when
the helper sits directly above its only caller.

**Wrappers that add nothing.**

```go
func getUserName(u User) string {
	return u.Name
}
```

**Options objects for one or two parameters** in a codebase of positional arguments.

**Interfaces with one implementation and no test double**, invented for a seam nobody asked for.

**Speculative generality**: a type parameter, a strategy map, or a plugin hook for the
one case that exists.

**`Shape`, `Data`, `Info`, `Manager`, `Helper`, `Util`, `Handler` suffixes** where the
domain has a real word. `UserShape` is `User`.

**Re-export shims** created for a two-file directory in a repo that imports by path: a
barrel `index.ts`, an `__init__.py` that only forwards names, a `mod.rs` of bare `pub
use` lines.

**Constants files** holding one string used once.

**Config knobs nobody requested**: a parameter defaulted to today's behaviour, added
"for flexibility".

### Not slop

- An extraction with two or more genuine call sites.
- An interface that exists because a test or a second adapter implements it.
- A named constant replacing a value repeated three times, or a magic number given a name.
- Structure the project's architecture already mandates (ports/adapters, layers, a
  module boundary the docs describe).

---

## 6. Duplication and dead code

### Slop

**Both paths kept.** The new implementation lands and the old one is left behind
"for reference" or behind a flag nobody will flip.

**Backwards-compatibility shims for code that never shipped.** If the old signature only
ever existed on this branch, there is nothing to be compatible with. Delete the shim and
update the call sites.

**Deprecation markers on brand-new code.**

**Copy-paste variants**: three near-identical functions differing in one literal.

**Unused exports, imports, parameters, and variables** the diff introduced.

**Orphaned files**: a module nothing imports, a script nothing calls, a fixture nothing
loads.

**Commented-out code.** Version control already has it.

**Placeholder code**: an empty handler wired to a control (`onClick={() => {}}`), a
branch whose body is only a TODO, a prop or emit declared and never read. The
interface promises behaviour that does not exist. A defect rather than a style call:
remove it, or report it when removing it would change a public contract.

**A hand-rolled copy of a helper the repo already has**, or of a standard-library
function, written inside the diff. A style call: it needs the repo to actually contain
the helper, and you should find it by searching, not by memory. Swap in the existing one
only when its behaviour is identical for every input the caller can send. If the two
differ, leave the code alone and report the difference.

### Not slop

- A genuine deprecation path for an API that has real external consumers.
- Duplication the project deliberately tolerates across module boundaries to avoid
  coupling. Check whether a shared helper would cross a layer the architecture forbids.
- Exports consumed by tests, tooling, or a public entry point. Grep before deleting, and
  count string and dynamic references, config files, fixtures, and tests as references,
  not only imports.

---

## 7. Test slop

### Slop

**Module mocking that replaces the thing under test's real seams.**

```ts
vi.mock("./user-store");
```

```py
@patch("app.services.user_store")    # patching the collaborator under test
@patch("app.services.clock")         # patching a seam the code could have taken
```

Prefer a real in-memory implementation or dependency injection. A test whose subject is
entirely mocked asserts only that the mock was configured. Go and Rust arrive at this
one differently: neither has module patching, so the tell there is an interface or
trait invented solely so a test can implement it, which is entry 5 wearing a test's
clothes.

**Asserting on the mock**: `expect(mockFn).toHaveBeenCalledWith(...)` as the *only*
assertion, with no check on the observable result.

**Tautologies**: `expect(true).toBe(true)`, `expect(result).toBeDefined()` as the sole
assertion, a test that recomputes the implementation and compares it to itself.

**Tests that restate the implementation line by line** rather than pinning behaviour.

**Snapshot tests added for logic** that a real assertion would express better.

**Bloated arrange blocks**: a fifty-line fixture where four fields matter.

**`describe` nesting three deep** in a suite that is otherwise flat.

**Skipped or `.only` tests** left in the diff.

**Test-only widening of production code.** An optional prop, a `default*` value, or a new
branch added to production code so a story or test can omit something that no live caller
omits. The fix is to give the test a realistic value, or a helper that supplies the full
contract, and leave the production type as it was. A style call: it needs the live callers
to confirm that the widening is unused.

### Not slop

- Mocking a genuine external dependency: network, clock, randomness, filesystem, payment
  provider.
- Verbose but meaningful table-driven cases.
- A snapshot pinning a serialised output format, which is exactly what snapshots are for.
- Setup that is long because the domain object genuinely is.

---

## 8. Prose slop

Applies to README, docs, comments-as-docs, PR descriptions, and commit messages in the diff.

### Slop

- Marketing voice: "comprehensive", "robust", "seamless", "powerful", "production-ready",
  "best-in-class", "enterprise-grade".
- AI vocabulary in comments and docs: *delve*, *leverage*, *showcase*, *underscore*,
  *pivotal*, *tapestry*. Rewrite the sentence in plain words the file already uses. A
  style call: it needs corroboration, and it never applies to data.
- Contrast framing: a claim set up by denying one that nobody made. "We didn't add a
  retry loop. We added resilience." "The problem is not the parser. It's the lock."
  Say the claim directly, keeping whatever either half states as fact and any reason the
  text gives. Add no reason of your own. A style call: it needs corroboration.
- Announcing a point in place of making it: "In this guide, we'll explore", "Before we
  dive in", "It's worth noting that", "Here's the catch:", "The result?". Cut the
  announcement and keep the claim. A style call: it needs corroboration.
- A sign-off that offers more help ("Let me know if you have more questions"). Some
  maintainers write this themselves, so it is a style call: it needs corroboration.
- Emoji section headers, ✅/❌ tables, and celebratory summaries in technical docs that
  use none.
- A README rewritten when the ask was a code change.
- A CHANGELOG entry nobody requested, or one written in release-notes voice for an
  internal change.
- The rule-of-three cadence: every list padded to exactly three items, every sentence
  built from three clauses.
- Restating the diff as documentation: "This PR adds a new function that..."
- Summary sections at the bottom of a doc that repeat the doc.
- Chatbot leftovers: "as an AI language model", "as of my last update", "knowledge
  cutoff", an apology for being unable to browse. So is a reply to a chat pasted into
  a file: "Great question!", "Certainly!", "You're absolutely right". Also the markup
  debris a paste drags along, such as `contentReference`, `oaicite`, `turn0search`,
  and `utm_source=` parameters on links.
- Unfilled placeholders the generator left behind: `// Your code here`, `TODO: fill
  in`, `<!-- describe this -->`, lorem ipsum, a `[link text](url)` never pointed
  anywhere.

The last two are defects rather than style calls. Nobody chose them, so there is no
local convention that could make them correct, and the only judgement needed is
whether the text is genuinely data (see the note at the top of this file).

### Not slop

- Docs the project's own conventions require for this kind of change.
- A changelog entry when the repo has a changelog policy.
- A contrast that corrects something the reader is likely to assume: "This is not a
  lock: a second writer still gets in." Cutting the "not" half loses the warning.
- Plain description of externally visible behaviour, defaults, and failure modes.

---

## 9. Structural slop

### Slop

- New files placed where the project does not put that kind of file, such as a `utils/` folder
  in a repo organised by feature, a test beside the source in a repo with a `tests/` tree.
- New config files (`.editorconfig`, `.prettierrc`, a second tsconfig) the task never
  needed.
- A dependency added for something the standard library or an existing dependency already
  does. Check `package.json` / `pyproject.toml` / `go.mod` before assuming it is new.
- Scripts, Dockerfiles, or CI jobs invented as scaffolding around the actual change.
- `.env.example` entries for variables the code does not read.

### Not slop

Anything the task genuinely required, and anything the project's layout documents.

---

## 10. Markup and styling slop

Templates, JSX, stylesheets, and utility classes. The linter rarely sees any of it, and
the repo's existing components are the only reference. Class order is the formatter's
job when the repo runs one (`prettier-plugin-tailwindcss` and the like): leave it.

### Slop

**Section labels in markup.** The element already says what it is.

```vue
<!-- Header section -->
<header class="flex items-center">
```

```tsx
{/* Submit button */}
<Button type="submit">Save</Button>
```

**Duplicate or conflicting utilities on one element**: `flex flex`, `p-4 px-4`,
`text-sm text-base`. One of them is dead, and which one wins depends on stylesheet
order, not on the attribute.

**Spelling a utility the long way where the repo uses the short one**: `w-10 h-10` in
a codebase that writes `size-10`, `px-4 py-4` where siblings write `p-4`. Only when
the repo already shows the short form; `size-*` does not exist before Tailwind 3.4.

**Arbitrary values that duplicate a scale step**: `w-[16px]` for `w-4`, `#3b82f6` for
the theme's `blue-500`. Compare every property the utility sets, not just the one in the
brackets: `text-sm` sets a line height as well as the size, so it does not replace
`text-[14px]` unless the line height already matches.

**Raw palette colours where the design system has semantic tokens.** `text-green-600
dark:text-green-400` in a project whose components write `text-success`, or a
`class="bg-red-500"` on a component that takes `color="error"`. Read two sibling
components to find the token, and replace only when it resolves to the same colour in
every theme the project ships. When it does not, the swap changes what renders: report
it instead.

**Importance and inline styles as a way out**: a `!` modifier or `!important`, or a
static inline `style` attribute, in a codebase that styles through classes.

**Framework imports the framework already supplies.** `import { ref, computed } from
"vue"` in a Nuxt project that relies on auto-imports, or `import React from "react"`
in a project on the automatic JSX runtime when nothing but JSX used it. A `React.`
reference anywhere else in the file, such as `React.useState`, still needs the import.

**CSS the diff added and nothing uses**: a selector no template references and no
framework or script adds at runtime (Vue Router's `router-link-active`, a class set
from code, a third-party widget's markup), a
declaration repeated in the same rule, a vendor prefix the build's autoprefixer
already adds.

### Not slop

- A markup comment that records a layout constraint, an accessibility reason, or a
  browser workaround: `<!-- Kept as a table: screen readers announce the row headers -->`.
- A raw colour where the design system has no matching token, such as a chart series or
  a brand asset.
- An arbitrary value that is genuinely off the scale, like a fixed header height from a
  spec.
- Explicit imports in a project that turned auto-imports off. Check the config.
- `!important` overriding third-party CSS the project cannot otherwise reach.
- An inline `style` bound to a runtime value, such as a dragged element's position or
  a progress width, that no class can express.

---

## 11. Language notes

**TypeScript / JavaScript**: the type-evasion section is where most of it lives. Also
watch for `Promise` chains in an `async`/`await` codebase, `require` in ESM, default
exports in a named-export project, and `React.FC` in a codebase that annotates props
directly.

**Python**: imports inside functions instead of at the top of the module (the tell is
almost always slop; the exception is a genuine circular-import or lazy-load workaround,
which deserves a comment saying so). Also: `except Exception` swallowing everything,
`Any` from `typing` used as an escape hatch, mutable default arguments, docstrings on
private helpers in a codebase that does not use them, and `if __name__ == "__main__"`
blocks bolted onto library modules.

**Go**: `if err != nil { return err }` without wrapping context in a codebase that wraps;
`interface{}` / `any` parameters; interfaces declared next to their implementation rather
than at the consumer; a `context.Context` threaded through functions that never use it.

**Rust**: `.unwrap()` / `.expect()` in library code that otherwise returns `Result`;
`.clone()` sprinkled to defeat the borrow checker; `#[allow(dead_code)]` on new code;
`Box<dyn Error>` where the crate has a real error enum.

**Shell**: `set -euo pipefail` added to a script collection that has none (or missing
where every sibling has it); `|| true` swallowing failures; useless `cat`.

**SQL / migrations**: a rollback that does not roll back; defensive `IF NOT EXISTS` on
a fresh migration in a project that does not use it.
