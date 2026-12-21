# Changelog

All notable changes to this skill are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/) and
[Semantic Versioning](https://semver.org/).

## [1.1.2] — 2026-12-21

### Fixed
- Genuine ROI Calculator v1.1 files were reported as a different version or as possibly edited. The shipped file shows "v1.0" on its Cover (E8) while its footers and Licence tab say v1.1, and Program Config C28 (Composite Risk Score) is a typed value rather than a formula. Both are now accepted for the standard edition. The Location-Adjusted Edition checks are unchanged.

## [1.1.1] — 2026-12-19

### Changed
- SKILL.md frontmatter made compliant with the Agent Skills specification: `name` is now the folder name (lowercase and hyphens only); `version`, `author` and the display name (for example `roi.build`) moved under `metadata`. Behaviour is unchanged.

## [1.1.0] — 2026-12-18

### Added
- `templates/memo-template.html` (tokens, header comment, logo embedded) and memo skeletons for both editions (`memo-skeleton-roi.json`, `memo-skeleton-loc.json`).
- `inspect` command: product, logic, version and whether the workbook holds stored results.
- Edited or different-version files: the user chooses to proceed or stop (`--accept-differences`).
- Lint now flags any remaining `[[...]]` brief placeholder. `examples/sample-memo.json`.
- Question template with a position marker.
- `docs/SETUP-GUIDE.md` and `docs/USER-GUIDE.md` replace `setup.md`.

### Changed
- Packaging aligned with the AI Readiness Assessment skill: setup, user and embed guides, templates, sample sessions, file table, data-handling and related-tools sections.

## [1.0.0] — 2026-12-18

### Added
- Initial release.
- Edition question first: AI Investment ROI Calculator v1.1 or Location-Adjusted Edition v2.0.
- Hard purchase-verification gate, shared with `roi.build` in design but implemented independently.
- Read-only harvest of the workbook's computed results, including scenarios, AI-adjusted Conservative case, gate summary and (Location-Adjusted) market context.
- Token system: every figure in a memo is substituted from the workbook; unknown tokens are errors.
- Memo lint: banned hype words, exclamation marks and hard-typed figures.
- `must-disclose` list: the harvest step flags unfavourable results that the memo has to state.
- Printable HTML memo and Markdown output.

### Known limitations
- The workbook must have stored results. A file never opened or recalculated is refused with instructions.
- The lint checks tone and typed figures; it cannot judge whether the narrative is accurate. The user is reminded to check the memo against the workbook.
- The memo is not sent or posted by the skill.
