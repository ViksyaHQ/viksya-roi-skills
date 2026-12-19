# Setup Guide

The skill is plain markdown plus a Python script and templates. There is nothing to build. Pick your platform below.

In every case you also need your purchased workbook: AI Investment ROI Calculator (v1.1) or Location-Adjusted Edition (v2.0), from [viksya.com](https://viksya.com). The skill verifies it at the start of each session and will not run without it.

## Claude Code / Claude Cowork (recommended)

1. Copy this whole folder to:
   - `.claude/skills/roi-pitch/` in your project, or
   - `~/.claude/skills/roi-pitch/` for all projects.
2. Start a session and say something like *"run roi.pitch"*, *"write a CFO memo from my ROI workbook"*, *"turn my ROI model into an executive memo"*.
3. Attach your purchased workbook when asked. Python and `openpyxl` are normally available in these environments, so outputs are generated automatically.

## Claude.ai (Projects)

1. Create a Project, for example "roi.pitch".
2. Paste the full text of `SKILL.md` into the Project's custom instructions.
3. Add `scripts/pitch_outputs.py`, `templates/memo-template.html`, `templates/memo-skeleton-roi.json`, `templates/memo-skeleton-loc.json`, `assets/viksya-logo.png` to the Project knowledge.
4. In a project chat, attach your workbook and ask for the session. Claude's code execution runs the script; if it is unavailable on your plan, see the fallback in the requirements table.

## ChatGPT / Codex (OpenAI)

Option A: create a Project, paste `SKILL.md` into its instructions, and upload `scripts/pitch_outputs.py`, `templates/memo-template.html`, `templates/memo-skeleton-roi.json`, `templates/memo-skeleton-loc.json`, `assets/viksya-logo.png` as project files.

Option B: create a Custom GPT, paste `SKILL.md` into Instructions, upload the other files as Knowledge, and enable **Code Interpreter & Data Analysis**.

## Gemini (Google)

1. Create a Gem and paste `SKILL.md` as its instructions.
2. Attach `scripts/pitch_outputs.py`, `templates/memo-template.html`, `templates/memo-skeleton-roi.json`, `templates/memo-skeleton-loc.json`, `assets/viksya-logo.png` as reference files in the conversation, together with any workbook.
3. Use Gemini's code execution where available.

## Any other LLM assistant

Paste `SKILL.md` into the assistant's system or custom instructions and provide the script and template files alongside your workbook. Minimum requirements are in the table below.

## Install paths at a glance

| Platform | Where it goes |
|---|---|
| Claude Code / Cowork, one project | `.claude/skills/roi-pitch/` |
| Claude Code / Cowork, all projects | `~/.claude/skills/roi-pitch/` |
| Claude.ai | A Project: `SKILL.md` as instructions, other files as knowledge |
| ChatGPT | A Project or Custom GPT: `SKILL.md` as instructions, other files as knowledge |
| Gemini | A Gem: `SKILL.md` as instructions |

## Requirements

| Capability | Needed for |
|---|---|
| File attachment + .xlsx reading | Purchase verification and the interview (required) |
| Python 3 + `openpyxl` | Writing and reading workbooks, building outputs |
| A way to recalculate a workbook (Excel, or LibreOffice headless) | Only if your workbook was saved without results |
| None beyond text | Dashboard or memo through the manual template path (fallback) |

## What the skill reads and writes

| Reads | Used for |
|---|---|
| Your completed, recalculated workbook (.xlsx) | Verification and the workbook's own results. The workbook is never changed. |
| Your answers in the conversation | Audience, decision requested, problem statement, gate criteria, risks and evidence. |

| Writes | What it is |
|---|---|
| `memo.html` | Self-contained, printable memo with the Viksya logo embedded. |
| `memo.md` | The same memo as Markdown, to paste into email or a document. |
| `values.json` and `tokens.json` | The workbook values used. Every figure in the memo is filled from these. |

The skill never stores anything beyond the session and never contacts any service of its own. Formulas, weightings and calculation logic stay in your purchased workbook. This skill never reads, reproduces or explains them.

## Platforms that need single-line JSON frontmatter

Some agent runners (for example OpenClaw-style runners) expect a single-line JSON metadata block instead of YAML frontmatter. Replace the frontmatter at the top of `SKILL.md` with:

```json
{"name": "roi.pitch", "version": "1.1.0", "description": "Turns a completed, purchased ROI workbook into a CFO-ready executive memo. Read-only.", "author": "Viksya (viksya.com / HV Digi Media)", "license": "Free to use and share with attribution. Not for resale or white-label use."}
```

Keep the body unchanged.

## Optional distribution settings

Copy `config/distribution.example.md` to `config/distribution.md` to set a purchase link, support contact and attribution line. Nothing in the skill depends on how you distribute it. If a value is empty, the skill refers users to viksya.com and never invents a link.

## Troubleshooting

| Symptom | What to do |
|---|---|
| Verification fails on a genuine file | Attach the original completed .xlsx, not a re-saved export. If it persists, email hello@viksya.com. |
| "Not recalculated" message | Open the file in Excel, let it calculate, save, and attach it again. |
| Unknown token error | A `{{token}}` in the memo is not in `tokens.json`. Use only the tokens listed there. |

---
Free companion skill by Viksya (viksya.com). Free to use and share with this notice intact. Not for resale or white-label use.
