# roi.diagnose

Free, LLM-agnostic companion skill from [Viksya](https://viksya.com).

Free check of an existing AI business case against five documented failure patterns (eight for the Location-Adjusted Edition).

## What it does

A short, one-question-at-a-time conversation that checks a business case the user already has against five failure patterns documented in the AI Investment ROI Calculator's user manual: vague ROI claims, single-outcome cases with no benefit ramp, no sensitivity testing, unstructured cost capture, and AI development cost treated as a single point. If the user is considering the Location-Adjusted Edition, three further checks cover currency and local cost basis, non-English language cost, and dependence on expansion benefits.

It asks which product the user is considering or using first.

## What it is not

- Not an ROI calculation: it produces no NPV, IRR, payback or verdict.
- Not gated: it never asks for a purchase or a file, and never touches a paid workbook.
- Not a data store: nothing from the session is kept.

## Prerequisites

An LLM chat interface that can load a `SKILL.md`-style instruction file. No code execution, files or API keys are needed.

## Setup

Short version: copy this folder to `.claude/skills/roi-diagnose/` (Claude Code or Cowork), or paste `SKILL.md` into a Project or custom assistant's instructions. Full steps for every platform are in [`docs/SETUP-GUIDE.md`](docs/SETUP-GUIDE.md).

## Usage

See [`docs/USER-GUIDE.md`](docs/USER-GUIDE.md). Allow about 3 minutes.

## What's in this repo

```
CHANGELOG.md                             Version history
LICENSE                                  Licence
README.md                                This file
SKILL.md                                 Conversational instructions (LLM-agnostic)
config/distribution.example.md           Optional purchase link, support contact, attribution
docs/SETUP-GUIDE.md                      Install on each platform, requirements, troubleshooting
docs/USER-GUIDE.md                       What a session looks like, good practice, FAQ
```

No proprietary formula, weighting or calculation logic from any Viksya product is included here.

## Data handling

The skill asks for no personal data and no confidential organisational data, and flags it if volunteered. It stores nothing beyond the session and contacts no service of its own. Your answers stay in your own assistant session.

## Related Viksya tools

`assume.build` for missing inputs; `roi.build` and `roi.pitch` with the purchased workbook. Learn more at [viksya.com](https://viksya.com).

## Support

Issues with this skill: open a GitHub issue in this repo. Questions about the products, licensing or purchases: hello@viksya.com or [viksya.com](https://viksya.com).

## Licence

Free to use and share with attribution. Not for resale or white-label use. See [`LICENSE`](LICENSE).

---
Free companion skill by Viksya (viksya.com). Free to use and share with this notice intact. Not for resale or white-label use.
