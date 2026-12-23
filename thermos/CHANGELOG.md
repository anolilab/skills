## thermos [2.2.1](https://github.com/anolilab/skills/compare/thermos%402.2.0...thermos%402.2.1) (2026-12-23)

### Bug Fixes

* check that gh or glab is installed before a skill uses it ([#116](https://github.com/anolilab/skills/issues/116)) ([7971731](https://github.com/anolilab/skills/commit/7971731a4d0244f8bfcd74e2b30a3f5ab969c3e4))

## thermos [2.2.0](https://github.com/anolilab/skills/compare/thermos%402.1.1...thermos%402.2.0) (2026-12-23)

### Features

* **thermos:** review GitLab merge requests against their target branch ([#115](https://github.com/anolilab/skills/issues/115)) ([2ea95ea](https://github.com/anolilab/skills/commit/2ea95eaa0e545a26652344f5ac71a1759cb50a4a))

## thermos [2.1.1](https://github.com/anolilab/skills/compare/thermos@2.1.0...thermos@2.1.1) (2026-12-21)

### Performance Improvements

* keep a case named results validated, restore thermos cwd fallback ([9d377d0](https://github.com/anolilab/skills/commit/9d377d02062dfe32e95077647efc4ba9af1f76f9))
* trim skill instructions current models no longer need ([1aeadbe](https://github.com/anolilab/skills/commit/1aeadbebd3663636014ad9cddfe9fdbedc8bad20))

## thermos [2.1.0](https://github.com/anolilab/skills/compare/thermos@2.0.0...thermos@2.1.0) (2026-12-18)

### Features

* flag risky agent settings and review against REVIEW.md ([#91](https://github.com/anolilab/skills/issues/91)) ([5ad128f](https://github.com/anolilab/skills/commit/5ad128f88d0f040db88cfa2bbd289188da42e512))
* **thermos:** review large changes in slices and add an opt-in second check ([#99](https://github.com/anolilab/skills/issues/99)) ([74a374f](https://github.com/anolilab/skills/commit/74a374fd0ac61c7715d0038701025274f757fe1e))
* **thermos:** trace multi-step operations and report incomplete reviews ([#92](https://github.com/anolilab/skills/issues/92)) ([09cb9dc](https://github.com/anolilab/skills/commit/09cb9dcaf93d12e5db7577576aadb454cce89745))

## thermos [2.0.0](https://github.com/anolilab/skills/compare/thermos@1.0.1...thermos@2.0.0) (2026-12-07)

### ⚠ BREAKING CHANGES

* **send:** the plugin is now send@anolilab. Anyone with ship@anolilab
installed reinstalls it with /plugin install send@anolilab, or with
npx skills add anolilab/skills --skill send.

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

### Features

* **send:** rename the ship plugin to send ([#78](https://github.com/anolilab/skills/issues/78)) ([61721e9](https://github.com/anolilab/skills/commit/61721e9e89e97f04682d16b7dfd163ca0152535c))

## thermos [1.0.1](https://github.com/anolilab/skills/compare/thermos@1.0.0...thermos@1.0.1) (2026-11-13)

### Bug Fixes

* **thermos:** launch the reviewers at effort high ([5b1f2d8](https://github.com/anolilab/skills/commit/5b1f2d8f2c4bf3a0670c4ff98301bf1c424e2614))

## thermos 1.0.0 (2026-11-11)

### Features

* **thermos:** add a double thermo-nuclear review skill ([#52](https://github.com/anolilab/skills/issues/52)) ([a01519b](https://github.com/anolilab/skills/commit/a01519b06031d559cb10794a0a5db5ccd81e97c7))
