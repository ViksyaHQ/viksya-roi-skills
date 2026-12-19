# Viksya ROI Companion Skills

Free, LLM-agnostic companion skills from [Viksya](https://viksya.com) for the **AI Investment ROI Calculator (v1.1)** and its **Location-Adjusted Edition (v2.0)**. Each skill asks which edition you use before it starts.

| Skill | Folder | Needs the purchased workbook? | What it gives you |
|---|---|---|---|
| `roi.diagnose` | [`roi-diagnose/`](roi-diagnose/) | No | A gap list for an existing AI business case, checked against five documented failure patterns (eight for the Location-Adjusted Edition). About 3 minutes. |
| `roi.build` | [`roi-build/`](roi-build/) | Yes | A filled, recalculated copy of your workbook, plus a branded Excel dashboard and a self-contained HTML dashboard. About 20 to 30 minutes. |
| `roi.pitch` | [`roi-pitch/`](roi-pitch/) | Yes (completed) | An executive memo for a CFO or investment committee, every figure taken from your workbook. About 15 to 25 minutes. |

Missing inputs? [`assume.build`](https://github.com/ViksyaHQ/viksya-assume-build) turns "we have no data" into a sourced Assumption Register and inputs for this workbook.

## Install

Each folder is a complete, standalone skill. Copy the folder you want to `.claude/skills/<folder>/` (Claude Code or Cowork), upload it as a skill in Claude, or paste its `SKILL.md` into a Project or custom assistant. Full steps per platform are in each folder's `docs/SETUP-GUIDE.md`.

## Optional: distribution settings

Copy `config/distribution.example.md` to `config/distribution.md` inside a skill folder to set a purchase link, support contact or attribution line. Empty values fall back to viksya.com.

## What is not in this repository

No proprietary formula, weighting or calculation logic from any Viksya workbook. The build and pitch skills read everything they need from your own purchased file at runtime.

## Support and licence

Skill issues: open a GitHub issue. Products, licensing or purchases: hello@viksya.com or [viksya.com](https://viksya.com/companion-skills).

Free to use and share with attribution. Not for resale or white-label use. See each folder's `LICENSE`.
