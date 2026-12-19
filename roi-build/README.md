# roi.build

Free, LLM-agnostic companion skill from [Viksya](https://viksya.com).

Fills the user's own purchased ROI workbook (ROI Calculator v1.1 or Location-Adjusted v2.0) and returns the filled file, a branded Excel dashboard and a self-contained HTML dashboard.

## What it does

A guided intake that asks which edition is in use, verifies the user's purchased workbook, collects program configuration, costs, benefits, scenario levers, AI non-linearity and staged-funding inputs (plus market, language and expansion benefits for the Location-Adjusted Edition), writes them into the workbook's labelled input cells, recalculates, and builds a branded Excel dashboard and a self-contained HTML dashboard from the workbook's own results.

## What it is not

- Not a replacement for the workbooks' logic: it never reads, reproduces or explains a formula.
- Not a verdict generator: it reports the workbook's own recommendation signal, labelled as the workbook's.
- Not usable without the purchased workbook: there is no paste-only fallback.

## Prerequisites

An LLM chat interface with code execution (Python 3 and `openpyxl`) and a way to recalculate a workbook (Excel or LibreOffice). A purchased copy of the relevant workbook from [viksya.com](https://viksya.com).

## Setup

Short version: copy this folder to `.claude/skills/roi-build/` (Claude Code or Cowork), or paste `SKILL.md` into a Project or custom assistant's instructions and add the script and template files as knowledge. Full steps for every platform are in [`docs/SETUP-GUIDE.md`](docs/SETUP-GUIDE.md).

## Usage

See [`docs/USER-GUIDE.md`](docs/USER-GUIDE.md). Allow about 20 to 30 minutes. To publish the HTML dashboard, see [`docs/EMBED-GUIDE.md`](docs/EMBED-GUIDE.md).

## What's in this repo

```
CHANGELOG.md                             Version history
LICENSE                                  Licence
README.md                                This file
SKILL.md                                 Conversational instructions (LLM-agnostic)
assets/viksya-logo.png                   Viksya logo
config/distribution.example.md           Optional purchase link, support contact, attribution
docs/EMBED-GUIDE.md                      Publishing the HTML dashboard
docs/SETUP-GUIDE.md                      Install on each platform, requirements, troubleshooting
docs/USER-GUIDE.md                       What a session looks like, good practice, FAQ
examples/sample-session-loc.json         Illustrative session JSON, Location-Adjusted
examples/sample-session-roi.json         Illustrative session JSON, ROI Calculator
scripts/build_outputs.py                 Verify, inspect, write, read results, build dashboards
templates/dashboard-template.html        Dashboard template with {{TOKENS}} and the logo embedded
```

No proprietary formula, weighting or calculation logic from any Viksya product is included here.

## Data handling

The skill asks for no personal data and no confidential organisational data, and flags it if volunteered. It stores nothing beyond the session and contacts no service of its own. Your workbook is processed in your own assistant session.

## Related Viksya tools

`assume.build` if you have no data for the inputs; `roi.pitch` to turn the completed workbook into a CFO memo. Learn more at [viksya.com](https://viksya.com).

## Support

Issues with this skill: open a GitHub issue in this repo. Questions about the products, licensing or purchases: hello@viksya.com or [viksya.com](https://viksya.com).

## Licence

Free to use and share with attribution. Not for resale or white-label use. See [`LICENSE`](LICENSE).

---
Free companion skill by Viksya (viksya.com). Free to use and share with this notice intact. Not for resale or white-label use.
