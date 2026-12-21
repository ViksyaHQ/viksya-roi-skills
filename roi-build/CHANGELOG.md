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
- Branded, values-only Excel dashboard (`dashboard.xlsx`) alongside the HTML dashboard.
- `templates/dashboard-template.html` with `{{TOKENS}}`, a header comment for the manual no-code path and the logo embedded. The script now fills the template.
- `inspect` command: reports `product`, `logic` and version status and returns an interview pack (labels, defaults and dropdown options) read from the user's own workbook.
- Modified or different-version files: the user chooses to proceed on their file (`--accept-differences`) or stop. Wrong product or edition is never overridable.
- Question template with a position marker, an evidence note per input, and pause and resume.
- `examples/sample-session-roi.json` and `sample-session-loc.json`.
- `docs/SETUP-GUIDE.md`, `docs/USER-GUIDE.md`, `docs/EMBED-GUIDE.md` replace `setup.md` and `embedding.md`. README now lists files, data handling and related tools.

### Changed
- Packaging aligned with the AI Readiness Assessment skill: setup, user and embed guides, templates, sample sessions, file table, data-handling and related-tools sections.

## [1.0.0] — 2026-12-18

### Added
- Initial release.
- Edition question first: AI Investment ROI Calculator v1.1 or Location-Adjusted Edition v2.0.
- Hard purchase-verification gate: checks edition, tab set, workbook version and a set of formula cells before any write; refuses and asks the user how to proceed on any mismatch.
- Field mapping for Program Config, Cost Model (19 lines), Benefits Model (20 lines), What-If levers, AI non-linearity inputs and Gate Planner (both editions), and Market Config, expansion benefits and their toggles (Location-Adjusted).
- Validates market, language, currency and toggle values against the workbook's own `Parameters` tab before writing.
- Read-only harvest of the workbook's own computed results; branded, self-contained, mobile-friendly HTML dashboard with an inline chart.
- Tested end to end on real copies of both workbooks: verify, write, recalculate (0 formula errors), harvest, render.

### Known limitations
- The mapping is pinned to ROI Calculator v1.1 and Location-Adjusted Edition v2.0. A later layout change is caught by `verify()` (it refuses to write) but needs a skill update.
- Gate criteria text is not written into the workbook; it belongs in the memo produced by `roi.pitch`.
- Observation for the product owner, not a skill defect: the Location-Adjusted workbook's Payback formula adds 0.5 to the first positive year where the standard edition subtracts 0.5, so the two editions report payback on different bases. The skill reports each workbook's own value unchanged.
- No purchase link is bundled. Supply one in `config/distribution.md`, or the skill refers users to viksya.com.
