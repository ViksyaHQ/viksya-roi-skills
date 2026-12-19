# User Guide

What to expect when you run roi.build, end to end. Time required: about 20 to 30 minutes.

Fills the user's own purchased ROI workbook (ROI Calculator v1.1 or Location-Adjusted v2.0) and returns the filled file and dashboards. Don't own the workbook yet? See [viksya.com](https://viksya.com).

## Before you start

Have ready:

- Your purchased workbook: the AI Investment ROI Calculator (v1.1) or the Location-Adjusted Edition (v2.0). The skill asks which, and checks the file matches your choice.
- Program basics: name, sponsor role, evaluation horizon (1 to 5 years), and the discount rate from your Finance team.
- Cost estimates: one-time (Year 0) and annual amounts for implementation, run, people and change, and governance. Rough figures are fine if you mark them as such.
- Benefit estimates: annual full run-rate value per line, with how each was quantified.
- Location-Adjusted only: deployment market, exchange rate, local monthly cost of the role replaced, and primary language.

## The session, step by step

**1. Choose the edition.** ROI Calculator or Location-Adjusted. The skill does not infer it.

**2. Attach your workbook.** The skill verifies the product, edition and version, and reads labels and defaults from your own file. If your file differs from the version the skill was built against, it tells you and asks whether to proceed on your file or stop.

**3. Program configuration.** Name, horizon, discount rate, ramp, buffers, and five yes/no risk questions.

**4. Market configuration.** Location-Adjusted only.

**5. Costs and benefits.** Each line is asked once, with a question counter (for example, Question 14 of 52), a unit, the workbook default, and an invitation to note where the figure comes from.

**6. Scenarios, AI non-linearity and gates.** The workbook's pre-filled values are shown as defaults. Give honest go probabilities for each gate.

**7. Review.** Every input in one table with its source. You confirm or change the three inputs that matter most.

**8. Write and recalculate.** The skill writes a copy of your workbook, recalculates it, and checks for formula errors.

Each question is shown in the same shape: a position marker, the label, the unit or scale, the default if there is one, and a short invitation to say where your figure comes from. You can answer with a value, "default", or "unsure". A figure you are unsure about is recorded as a placeholder and listed at review, never silently filled.

You can pause at any point. The skill gives you a small file with your answers so far, and you attach it in a new session to carry on. It holds inputs only.

## Your results

| Output | What it's for |
|---|---|
| `<workbook>_filled.xlsx` | Your own workbook with inputs written. Open it in Excel to keep working. |
| `dashboard.xlsx` | Branded executive dashboard for packs and meetings. Values only. |
| `dashboard.html` | Self-contained web dashboard. Open in any browser, email it, or embed it. See the Embed Guide. |

To publish the HTML dashboard on an intranet or wiki, see the [Embed Guide](EMBED-GUIDE.md).

## Good practice

- **Use evidence, not aspiration.** Say where a figure comes from. A sourced estimate is easier to defend.
- **Keep it anonymised.** Role titles and client labels are enough. Do not enter personal data, employee names or confidential client figures.
- **Re-assess.** Re-run when assumptions change: a new quote, a revised ramp, or a gate decision. Keep each filled workbook; the series shows how the case moved.
- **Related tools.** `assume.build` if you have no data for the inputs; `roi.pitch` to turn the completed workbook into a CFO memo.

## Questions people ask

**Can I skip the Excel step and just get a dashboard?**  
No. The dashboard is built from your workbook's own results, so the workbook comes first.

**My file says it differs from the original. What does that mean?**  
One or more calculated cells no longer contain formulas, or the version number differs. You choose to proceed on your file, in which case your file's own results govern, or stop and attach an unmodified copy.

**Does it tell me whether to invest?**  
No. It reports the workbook's own recommendation signal, labelled as the workbook's. The decision belongs to your organisation and Finance.

**Where do my gate criteria go?**  
Not into the workbook. Use `roi.pitch` to put them in a memo.

## What the skill will not answer

The skill will not disclose the products' internal formulas, weightings or thresholds. That logic is part of the paid products. It also does not give financial advice or a verdict on whether to proceed. For product, licensing or version questions: [viksya.com](https://viksya.com) or hello@viksya.com.

---
Free companion skill by Viksya (viksya.com). Free to use and share with this notice intact. Not for resale or white-label use.
