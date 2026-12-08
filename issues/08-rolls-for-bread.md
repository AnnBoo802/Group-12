# Card 8: Rolls of month M−1 for the bread forecast (plan hypothesis 7)

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md), hypothesis 7 · Created 2026-12-06*

## Hypothesis
The rolls deviation in month M−1 does not improve the bread forecast for month M+1. On the training years: 47 months, p = 0.77, R² 0.530 → 0.531 (CANVAS block 2, H4). Bread and rolls do move together day by day after the calendar is removed (0.43), but only short-term, which monthly planning cannot use (`1_DatasetCharacteristics/annika-time-series.ipynb`).

## Change
Bread model of card 2 **with vs without** one input: the average rolls deviation from the usual weekday × month level in month M−1. Nothing else changes.

## Decision rule
Drop unless the bread validation MAPE is at least 0.5 points lower.

*Minimum gain (Annika, 2026-12-08; team confirms): an improvement counts only if it is at least 0.5 MAPE points.*

## Checks
- **Stay green:** all earlier checks.
- **New:**
  - check 8 (M−1 rule) for this feature: for every row, the latest rolls date used is on or before the last day of month M−1
  - the usual level is computed from training dates only.

## Blocked by
Card 2.
