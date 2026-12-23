## send [1.1.2](https://github.com/anolilab/skills/compare/send%401.1.1...send%401.1.2) (2026-12-23)

### Bug Fixes

* check that gh or glab is installed before a skill uses it ([#116](https://github.com/anolilab/skills/issues/116)) ([7971731](https://github.com/anolilab/skills/commit/7971731a4d0244f8bfcd74e2b30a3f5ab969c3e4))

## send [1.1.1](https://github.com/anolilab/skills/compare/send@1.1.0...send@1.1.1) (2026-12-21)

### Performance Improvements

* trim skill instructions current models no longer need ([1aeadbe](https://github.com/anolilab/skills/commit/1aeadbebd3663636014ad9cddfe9fdbedc8bad20))

## send [1.1.0](https://github.com/anolilab/skills/compare/send@1.0.0...send@1.1.0) (2026-12-18)

### Features

* **thermos:** review large changes in slices and add an opt-in second check ([#99](https://github.com/anolilab/skills/issues/99)) ([74a374f](https://github.com/anolilab/skills/commit/74a374fd0ac61c7715d0038701025274f757fe1e))

## send 1.0.0 (2026-12-07)

### ⚠ BREAKING CHANGES

* **send:** the plugin is now send@anolilab. Anyone with ship@anolilab
installed reinstalls it with /plugin install send@anolilab, or with
npx skills add anolilab/skills --skill send.

Co-authored-by: Claude Opus 5.5 <noreply@anthropic.com>

### Features

* **send:** rename the ship plugin to send ([#78](https://github.com/anolilab/skills/issues/78)) ([61721e9](https://github.com/anolilab/skills/commit/61721e9e89e97f04682d16b7dfd163ca0152535c))

## ship [1.0.1](https://github.com/anolilab/skills/compare/ship@1.0.0...ship@1.0.1) (2026-11-23)

### Bug Fixes

* **babysit-pr,ship:** wait for a bot's full review and keep queued PRs gated ([#64](https://github.com/anolilab/skills/issues/64)) ([14b14b7](https://github.com/anolilab/skills/commit/14b14b7d2ba232933a358c1faac7357f44aacd3b))

## ship 1.0.0 (2026-11-17)

### Features

* **ship:** add a ship skill and a file-pr skill ([34ee20d](https://github.com/anolilab/skills/commit/34ee20d76dd822565cb043a6a96a18bc13298760))
