# roi.pitch

Free, LLM-agnostic companion skill from [Viksya](https://viksya.com).

Turns the user's own completed ROI workbook into a CFO-ready executive memo in which every figure comes from the workbook.

## What it does

A skill that asks which edition is in use, verifies the user's completed workbook, reads its results (never writing to it), gathers a short brief (audience, decision requested, problem, gate criteria, risks, evidence), and drafts an executive memo. The narrative uses `{{tokens}}` for every figure; the script fills them from the workbook, lints the memo for hype words and hard-typed numbers, and renders a printable HTML memo and a Markdown version.

## What it is not

- Not a way to change the workbook: it only reads results.
- Not a verdict generator: it may quote the workbook's recommendation signal, attributed to the workbook.
- Not a way to hide a weak case: unfavourable results (for example a negative Conservative case) must appear in the memo.

## Prerequisites

An LLM chat interface with code execution (Python 3 and `openpyxl`). The user's completed, recalculated workbook from [viksya.com](https://viksya.com).

## Setup

Short version: copy this folder to `.claude/skills/roi-pitch/` (Claude Code or Cowork), or paste `SKILL.md` into a Project or custom assistant's instructions and add the script and template files as knowledge. Full steps for every platform are in [`docs/SETUP-GUIDE.md`](docs/SETUP-GUIDE.md).

## Usage

See [`docs/USER-GUIDE.md`](docs/USER-GUIDE.md). Allow about 15 to 25 minutes.

## What's in this repo

```
CHANGELOG.md                             Version history
LICENSE                                  Licence
README.md                                This file
SKILL.md                                 Conversational instructions (LLM-agnostic)
assets/viksya-logo.png                   Viksya logo
config/distribution.example.md           Optional purchase link, support contact, attribution
docs/SETUP-GUIDE.md                      Install on each platform, requirements, troubleshooting
docs/USER-GUIDE.md                       What a session looks like, good practice, FAQ
examples/sample-memo.json                Illustrative completed memo
scripts/pitch_outputs.py                 Verify, inspect, read results, render memo
templates/memo-skeleton-loc.json         Memo skeleton, Location-Adjusted Edition
templates/memo-skeleton-roi.json         Memo skeleton, ROI Calculator
templates/memo-template.html             Memo template with {{TOKENS}} and the logo embedded
```

No proprietary formula, weighting or calculation logic from any Viksya product is included here.

## Data handling

The skill asks for no personal data and no confidential organisational data, and flags it if volunteered. It stores nothing beyond the session and contacts no service of its own. Your workbook is processed in your own assistant session.

## Related Viksya tools

`roi.build` to fill the workbook first; `assume.build` for the underlying assumptions. Learn more at [viksya.com](https://viksya.com).

## Support

Issues with this skill: open a GitHub issue in this repo. Questions about the products, licensing or purchases: hello@viksya.com or [viksya.com](https://viksya.com).

## Licence

Free to use and share with attribution. Not for resale or white-label use. See [`LICENSE`](LICENSE).

---
Free companion skill by Viksya (viksya.com). Free to use and share with this notice intact. Not for resale or white-label use.
