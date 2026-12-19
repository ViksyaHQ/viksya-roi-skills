# Changelog

All notable changes to this skill are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/) and
[Semantic Versioning](https://semver.org/).

## [1.1.1] — 2026-12-19

### Changed
- SKILL.md frontmatter made compliant with the Agent Skills specification: `name` is now the folder name (lowercase and hyphens only); `version`, `author` and the display name (for example `roi.build`) moved under `metadata`. Behaviour is unchanged.

## [1.1.0] — 2026-12-18

### Added
- Question position markers and answer options in each question.
- Related free companions named once at the end.
- `docs/SETUP-GUIDE.md` and `docs/USER-GUIDE.md` replace `setup.md`.

### Changed
- Packaging aligned with the AI Readiness Assessment skill: setup, user and embed guides, templates, sample sessions, file table, data-handling and related-tools sections.

## [1.0.0] — 2026-12-18

### Added
- Initial release.
- Edition question first (ROI Calculator, Location-Adjusted Edition, or not sure).
- Five checks drawn from the ROI Calculator user manual (section 1.3), shared by both editions.
- Three Location-Adjusted checks (currency and local cost basis, non-English language cost, expansion-benefit dependence).
- Free and ungated by design: no file is requested at any point.
- Distribution-neutral: optional `config/distribution.md` supplies the purchase link, support contact and attribution; nothing about hosting or hand-off is hard-coded.

### Known limitations
- The checks reflect patterns the product's own manual states publicly. They are not a review of the user's financial model.
- No purchase link is bundled. Supply one in `config/distribution.md` before publishing, or the skill refers users to viksya.com.
