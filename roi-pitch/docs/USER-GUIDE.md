# User Guide

What to expect when you run roi.pitch, end to end. Time required: about 15 to 25 minutes.

Turns a completed, purchased ROI workbook into a CFO-ready executive memo. Read-only. Don't own the workbook yet? See [viksya.com](https://viksya.com).

## Before you start

Have ready:

- Your completed workbook, recalculated (open and save it in Excel if unsure).
- The audience (CFO, CIO, steering committee, board) and the decision you want.
- Two or three anonymised sentences on the problem the program addresses.
- Measurable criteria for each of the three gates.
- Your top three risks with a mitigation each, and who validated the largest benefit lines.

## The session, step by step

**1. Choose the edition.** ROI Calculator or Location-Adjusted.

**2. Attach your completed workbook.** The skill verifies it and checks it holds stored results. If your file differs from the original, it asks whether to proceed on your file or stop.

**3. Fact sheet.** The skill shows the headline figures and asks you to confirm they match your workbook.

**4. Brief.** Six short questions, with a question counter.

**5. Draft.** The skill fills a memo skeleton with your words. Figures are placeholders that the script fills from the workbook; the skill never types a number itself.

**6. Check.** A lint step flags hype words, exclamation marks, hard-typed figures and unfilled placeholders. Every unfavourable result in the workbook must appear in the memo.

Each question is shown in the same shape: a position marker, the label, the unit or scale, the default if there is one, and a short invitation to say where your figure comes from. You can answer with a value, "default", or "unsure". A figure you are unsure about is recorded as a placeholder and listed at review, never silently filled.

You can pause at any point; the skill keeps the brief so far and you can resume in a new session by pasting it.

## Your results

| Output | What it's for |
|---|---|
| `memo.html` | Printable memo for a board pack or email attachment. |
| `memo.md` | Plain text to paste into an email or document. |

The memo is for you to review before it goes anywhere. The skill does not send or post it. Check every figure against your workbook, and agree the gate criteria with Finance.

## Good practice

- **Use evidence, not aspiration.** Say where a figure comes from. A sourced estimate is easier to defend.
- **Keep it anonymised.** Role titles and client labels are enough. Do not enter personal data, employee names or confidential client figures.
- **Re-assess.** If the workbook changes, re-run `harvest` and `render` so the memo figures follow it. Keep dated copies.
- **Related tools.** `roi.build` to fill the workbook first; `assume.build` for the underlying assumptions.

## Questions people ask

**Why does the memo lead with the downside?**  
The Conservative and AI-adjusted cases are shown before the Aggressive case so the reader sees the risk first. Unfavourable results in your workbook must be stated.

**Can I edit the memo wording?**  
Yes. Edit `memo.md`, or ask the assistant to revise the draft and re-render. Keep the figures as tokens so they stay tied to the workbook.

**Why was my gate criterion flagged?**  
A percentage or currency amount typed into the memo is flagged as a hard-typed figure. Phrase the criterion without the number, or agree the number with Finance and add it after rendering.

## What the skill will not answer

The skill will not disclose the products' internal formulas, weightings or thresholds. That logic is part of the paid products. It also does not give financial advice or a verdict on whether to proceed. For product, licensing or version questions: [viksya.com](https://viksya.com) or hello@viksya.com.

---
Free companion skill by Viksya (viksya.com). Free to use and share with this notice intact. Not for resale or white-label use.
