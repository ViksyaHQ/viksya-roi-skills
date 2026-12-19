# Setup Guide

The skill is a single markdown file. There is nothing to build and no code to run. Pick your platform below.

No purchase is needed. This skill never asks for a file.

## Claude Code / Claude Cowork (recommended)

1. Copy this whole folder to:
   - `.claude/skills/roi-diagnose/` in your project, or
   - `~/.claude/skills/roi-diagnose/` for all projects.
2. Start a session and say something like *"run roi.diagnose"*, *"check my AI business case for gaps"*, *"diagnose my AI ROI case"*.
3. Answer the questions as they come.

## Claude.ai (Projects)

1. Create a Project, for example "roi.diagnose".
2. Paste the full text of `SKILL.md` into the Project's custom instructions.
3. Nothing else is needed.
4. In a project chat, ask for the session.

## ChatGPT / Codex (OpenAI)

Option A: create a Project, paste `SKILL.md` into its instructions.

Option B: create a Custom GPT, paste `SKILL.md` into Instructions.

## Gemini (Google)

1. Create a Gem and paste `SKILL.md` as its instructions.
2. Start a conversation with the Gem.
3. No code is needed.

## Any other LLM assistant

Paste `SKILL.md` into the assistant's system or custom instructions. Minimum requirements are in the table below.

## Install paths at a glance

| Platform | Where it goes |
|---|---|
| Claude Code / Cowork, one project | `.claude/skills/roi-diagnose/` |
| Claude Code / Cowork, all projects | `~/.claude/skills/roi-diagnose/` |
| Claude.ai | A Project: `SKILL.md` as instructions |
| ChatGPT | A Project or Custom GPT: `SKILL.md` as instructions |
| Gemini | A Gem: `SKILL.md` as instructions |

## Requirements

| Capability | Needed for |
|---|---|
| A chat interface | Everything. No code, no files. |

## What the skill reads and writes

| Reads | Used for |
|---|---|
| Your answers in the conversation | Nothing else. It never asks for a file. |

| Writes | What it is |
|---|---|
| Gap list | In the conversation: each flagged pattern in plain language, with one sentence on why it matters. |

The skill never stores anything beyond the session and never contacts any service of its own. Formulas, weightings and calculation logic stay in your purchased workbook. This skill never reads, reproduces or explains them.

## Platforms that need single-line JSON frontmatter

Some agent runners (for example OpenClaw-style runners) expect a single-line JSON metadata block instead of YAML frontmatter. Replace the frontmatter at the top of `SKILL.md` with:

```json
{"name": "roi.diagnose", "version": "1.1.0", "description": "Free three-minute check of an existing AI business case against common gaps.", "author": "Viksya (viksya.com / HV Digi Media)", "license": "Free to use and share with attribution. Not for resale or white-label use."}
```

Keep the body unchanged.

## Optional distribution settings

Copy `config/distribution.example.md` to `config/distribution.md` to set a purchase link, support contact and attribution line. Nothing in the skill depends on how you distribute it. If a value is empty, the skill refers users to viksya.com and never invents a link.

## Troubleshooting

| Symptom | What to do |
|---|---|
| It asked for a file | It should not. Say that no file is needed and continue. |

---
Free companion skill by Viksya (viksya.com). Free to use and share with this notice intact. Not for resale or white-label use.
