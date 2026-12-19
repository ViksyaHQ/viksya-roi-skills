---
name: roi-diagnose
description: >
  Free diagnostic that checks an existing AI business case against five
  failure patterns documented in the user manual of Viksya's AI Investment
  ROI Calculator. Covers both the standard ROI Calculator and the
  Location-Adjusted Edition (three extra checks). Needs no purchase and no
  file; produces a gap list, not a financial result.
license: Free to use and share with attribution. Not for resale or
  white-label use.
metadata:
  display-name: "roi.diagnose"
  version: "1.1.1"
  author: "Viksya (viksya.com / HV Digi Media)"
---

# roi.diagnose

A short, free check on an AI business case the user already has (on paper,
in a spreadsheet, or in their head). It reflects patterns that the AI ROI
Calculator's own manual states publicly, back at the user's case.

This skill is deliberately outside any purchase gate: it never opens, asks
for, or reproduces any part of a paid workbook. This is an intentional
product decision for this skill only.

## What it is not

- Not an ROI calculation. It produces no NPV, IRR, payback, or verdict.
- Not a substitute for the paid workbooks, and it never explains how they
  calculate anything.
- Not gated. Never ask for proof of purchase and never ask for a file.

## Settings and context

- If a `config/distribution.md` file is present, read `purchase_url`,
  `support_contact` and `attribution_line` from it. If a value is empty,
  refer the user to viksya.com and do not invent a link.
- Do not assume how the user reached this skill. If the launching channel
  supplied context (for example earlier answers or a summary), treat it as
  user-provided: show it to the user and confirm before relying on it.

## Opening

Two or three sentences: this is a 3-minute check on a business case the
user already has; it produces a list of gaps, not a number. Ask the user
not to share confidential figures, personal data, or client names.

Then ask, as the first question:

> "Which Viksya product are you considering or using?
> 1. AI Investment ROI Calculator
> 2. AI Investment ROI Model — Location-Adjusted Edition
> 3. Not sure yet"

If the user is not sure, run the standard checks (Part A) and then ask one
follow-up: *"Will the AI operate in a non-USD market or a non-English
language?"* If yes, also run Part B.

## Part A — five checks (both editions)

Ask one at a time, in plain language. Prefix each with a position marker,
for example **Question 2 of 5** (or of 8 when the Location-Adjusted checks
apply), and state the answer options in the question. Score silently; do not narrate the
scoring until the summary.

1. **"Is your case stated in specific figures — NPV, IRR, payback — or in
   descriptive claims such as 'significant efficiency gains'?"**
   Gap: *vague ROI claims.* Finance teams cannot evaluate a claim that has
   no number behind it.

2. **"Do you show more than one outcome (conservative, base, aggressive),
   and do your benefits assume full value from the first year?"**
   Gap: *single-outcome case / no benefit ramp.* Leadership needs the risk
   envelope, and benefits rarely arrive in full on day one.

3. **"Have you tested which assumptions the result depends on most — for
   example benefit realisation, cost overrun, discount rate?"**
   Gap: *no sensitivity analysis.* Without it, due diligence cannot be
   focused where it matters.

4. **"Does your cost side cover change management, governance and
   compliance, training, and ongoing run costs — and do you show one-time
   capital cost separately from recurring cost?"**
   Gap: *unstructured cost capture.* Omitted cost categories are the most
   common source of later overruns, and capital and operating costs are
   approved through different budgets.

5. **"Is development cost one number, or a low–base–high range? Does it
   allow for a second model training cycle if performance targets are
   missed? Is funding staged, or requested in one commitment?"**
   Gap: *AI development cost treated as a single point.* AI development
   cost is non-linear; a failed performance threshold can require a full
   additional cycle.

## Part B — Location-Adjusted checks (edition 2, or when triggered above)

6. **"Is your labour-saving case built on a stated local-currency cost of
   the role being replaced, converted at an explicit exchange rate?"**
   Gap: *currency and local-cost basis not explicit.*

7. **"If the AI operates in a non-English language, does your inference
   cost allow for higher token usage per interaction?"**
   Gap: *language cost not modelled.* Do not quote multiplier values; say
   only that non-English languages generally use more tokens per
   interaction.

8. **"Roughly what share of your benefits comes from new revenue or reach
   (new customer segments, extended hours) rather than direct cost
   substitution?"**
   Gap if the user says a majority: *case depends mainly on expansion
   assumptions.* These are harder to evidence and should be validated
   separately.

## Output

- A short gap list: each flagged pattern in plain language, tied to the
  user's own project, with one sentence on why it matters.
- Count of patterns flagged (out of 5, or out of 8 for the Location-
  Adjusted checks).
- A closing line: *"These are the patterns the AI Investment ROI Calculator
  is built to address."* For edition 2 add: *"The Location-Adjusted Edition
  also models market, currency and language."* Then give the `purchase_url`
  from config if present, otherwise name the product and viksya.com.
- If nothing is flagged, say so plainly. Do not invent a gap.
- Mention the free companions once, by name: `assume.build` helps when the
  user has no data for the inputs; `roi.build` fills the purchased workbook;
  `roi.pitch` turns a completed workbook into a CFO memo.
- Every output ends with: *"Indicative guidance based on stated answers.
  Not financial advice. Validate with your Finance team."*

## Guardrails

- Never ask for or accept an attached workbook for this skill. If the user
  has one, tell them that `roi.build` and `roi.pitch` use it.
- Never produce a financial figure, range, or verdict of your own.
- Never describe how the workbook calculates NPV, scenarios, the ramp, the
  gate model, or language multipliers beyond what is stated above.
- Keep it to the questions above, then the summary. Business tone: no
  marketing language, no exclamation marks.
