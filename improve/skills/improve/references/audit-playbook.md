# Audit playbook

What to look for in each category, and the shape every finding takes. Scale depth to the
repository: a 2,000-line CLI gets a lighter pass than a monorepo.

A finding needs evidence. "Probably has N+1 queries" is not one. `orders/api.ts:142 runs
one query per order item inside a loop` is.

## Contents

- [1. Correctness](#1-correctness)
- [2. Security](#2-security)
- [3. Performance](#3-performance)
- [4. Test coverage](#4-test-coverage)
- [5. Tech debt and architecture](#5-tech-debt-and-architecture)
- [6. Dependencies and migrations](#6-dependencies-and-migrations)
- [7. Developer tooling](#7-developer-tooling)
- [8. Docs](#8-docs)
- [9. Direction](#9-direction)
- [Finding format](#finding-format)
- [Ranking](#ranking)

## 1. Correctness

Bugs found by reading, which is the category to trust most.

- Swallowed errors: empty `catch`, a log-and-continue on a critical path, no error state
  in UI code.
- Async hazards: promises nobody awaits, shared state raced between callers, listeners and
  timers never cleaned up, stale closures in effects.
- Null flows: `!` on a value that can be null, optional chaining that hides a value which
  must exist, unchecked indexing.
- Boundaries: off by one, empty collections, time zone and locale assumptions, counters
  that can overflow.
- State: combinations the types allow but the product cannot reach, a `default:` branch
  that silently does nothing.
- Concurrency: check-then-act on a shared resource, several writes with no transaction,
  retried operations (webhooks, queues) that are not idempotent.
- Type escapes: clusters of `any`, `as`, and `@ts-ignore`. Each is a place the compiler
  was overruled.
- Leaks: handles, connections, and subscriptions with no `finally`.

## 2. Security

Report only what the code itself supports. Frame each finding as maintenance: the code
pattern, the production impact, and the remediation. Keep plans at the level of code
changes, configuration, and tests. Do not include strings that demonstrate a misuse or
step-by-step instructions for one.

Never copy a secret into a finding or plan. Give `file:line` and the credential type, and
have the fix include rotation, not only removal.

Platform conventions are intended behaviour: honouring `https_proxy`, reading `~/.netrc`,
a local development tool that runs the configured package manager. A tradeoff written
down in an ADR is settled too. Flag these only when the implementation adds risk beyond
the convention or the decision. A stale ADR is itself a finding: if the code drifted from
what the record says, report the drift. Do not use the record to suppress it.

- Credentials: keys, tokens, or passwords in the source, a committed `.env`, secrets
  written to logs or history stores.
- Untrusted data reaching an interpreter: SQL or shell built from request data, HTML sinks
  fed by user content, dynamic code execution on runtime input, file paths built from
  request data. Name the safer API or validation boundary.
- Access control: endpoints or server actions with no server-side identity check,
  authorization enforced only in the client, object access by ID with no ownership or
  tenant check, state-changing routes with no request authenticity check.
- Input contracts: request bodies trusted without schema validation, uploads with no type,
  size, or storage limits, request data assigned wholesale into persistence models.
- Dependencies: run the ecosystem's audit command read-only. Report critical and high
  advisories that affect reachable runtime code or the build and release path.
- Configuration: credentialed CORS that is too broad, missing hardening headers where
  sensitive pages exist, cookies without `HttpOnly`, `Secure`, or `SameSite`, debug output
  left on in production config.
- Data minimization: personal data in logs, stack traces or internal errors in responses.

## 3. Performance

Algorithmic and architectural wins, not micro-optimizations.

- A query or fetch per item inside a loop or per rendered row.
- Nested scans over one collection, or a repeated `find` inside a hot loop where a keyed
  map belongs.
- The same expensive computation or fetch repeated per request or render, with no cache at
  a clear boundary.
- Over-fetching, unbounded lists with no pagination, large payloads sent to clients.
- Frontend: heavy dependencies for trivial use, no code splitting on rarely used routes,
  unoptimized images and fonts, data fetched on the client that was available at render.
  Defer to the framework's own conventions.
- Backend: work that belongs in a queue, indexes implied by query patterns (say "verify";
  do not claim one is missing without the schema), a connection per request.
- CI: no caching, redundant steps, tests that could run in parallel.

## 4. Test coverage

The question is which untested code is dangerous, not what the percentage is.

- Find the critical paths (money, auth, data changes, the thing the repository exists for)
  and check which have no tests or trivial ones.
- High churn with no tests is the top refactoring risk. Mark it "characterization tests
  first".
- Weak tests: ones that assert nothing, mocks that test themselves, snapshots nobody reads,
  real timers, real network, order dependence.
- Missing layers: unit tests only with nothing at an API boundary, or slow end-to-end tests
  for what a unit test would catch.
- Is there one command that says the code works? If not, that is finding number one.

## 5. Tech debt and architecture

- The same logic written in three or more places, or copies that drifted apart.
- Layering breaks: UI reaching into data internals, import cycles, a `utils` module that
  everything imports.
- Dead code: unused modules, flags rolled out long ago that still branch, commented-out
  blocks, dependencies nothing imports.
- Files and functions an order of magnitude larger than the rest, with deep nesting or
  double-digit parameter lists.
- Several ways of doing one thing (fetching, error handling, styling). Pick the one the
  team converged on most recently and plan the consolidation.
- An abstraction with one implementation, or a change that always touches N files at once.

## 6. Dependencies and migrations

- Major-version lag on the core framework or runtime where staying behind has a cost:
  end of life, a security-fix cutoff, ecosystem incompatibility. Not every minor bump.
- Deprecated APIs with a removal date.
- Abandoned dependencies (archived, years without a release) on critical paths.
- Two libraries doing one job, and version drift across a monorepo.
- For each migration, estimate the blast radius in files touched. It decides whether to
  recommend it at all.

## 7. Developer tooling

- Missing or broken typecheck, lint, formatter, hooks, or editorconfig.
- Feedback loops measured in minutes: slow dev server or test startup, no watch mode.
- Setup steps in the README that are wrong, undocumented environment variables, no
  `.env.example`.
- No `AGENTS.md` or `CLAUDE.md`, where agents will be executing plans. Recommend one and
  put its outline in a plan.
- Logs with no structure or request IDs, so debugging needs a code change.

## 8. Docs

Lowest priority. Flag only where the gap has a concrete cost:

- A published package's public API with no reference.
- A decision nobody can reconstruct, in an area people keep arguing about.
- Docs that are wrong now (setup steps, examples that no longer compile), which is worse
  than missing docs.

## 9. Direction

What the codebase wants to become. Every suggestion must cite evidence from the repository.
One that fits any project in the category ("add dark mode") is noise.

Sources of grounded signal:

- Unfinished intent: TODO clusters around one theme, flags never rolled out, stubbed
  modules, abandoned work in the history.
- Promised and missing: README or roadmap claims with no code, options that do nothing. A
  PRD or `PRODUCT.md` naming users or directions the code has not reached is the strongest
  grounding. Never propose what a decision record rejected. Note the contradiction.
- Asymmetries: export with no import, create with no bulk create, webhooks out but not in,
  an internal API that callers hand-rolled around.
- The adjacent possible: what the architecture makes cheap, such as a plugin system one
  interface away or a public API one route file from the service layer.
- Work users do by hand around the project, visible in docs, examples, or issues.

Impact here means product value: who wants it and why now. Confidence means how well
grounded it is, not whether it is the right call. Effort is coarser, and says so. A chosen
direction finding usually becomes a design or spike plan (investigate, prototype, define
the API, list open questions), not a build-it plan.

## Finding format

Every finding from every category, and every subagent, comes back in this shape:

```markdown
### [CATEGORY-NN] Short imperative title

- **Evidence**: `path/file.ts:123` and what is there. 2 to 5 strongest locations, then
  "and about N similar sites" if widespread.
- **Impact**: what goes wrong or what is being paid. Concrete: "every order-list render
  runs 1+N queries", not "suboptimal".
- **Effort**: S (hours), M (about a day), L (several days), for the fix including tests.
- **Risk**: what the fix could break. LOW, MED, or HIGH, and one line why.
- **Confidence**: HIGH (read it, certain), MED (strong signal, needs checking), LOW
  (a smell). LOW findings get an "investigate" plan, not a "fix" plan.
- **Fix sketch**: one to three sentences, enough to judge the effort.
```

## Ranking

Order by leverage: impact divided by effort, discounted by confidence and by the risk of
the fix. Tiebreakers, in order:

1. Whatever unblocks other findings (a verification baseline, characterization tests)
   goes first.
2. A high-confidence security finding beats an equal-leverage finding of another kind.
3. Prefer fixes with a clean verification story. Cheap executors succeed at those.
4. "Not worth doing" is a verdict. Record it with one line of reasoning.
