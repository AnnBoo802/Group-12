# Card 9 (optional): Year-ago value / level

*Labels: `experiment`, `ready-for-agent` · Source: proposal in `1_DatasetCharacteristics/annika-time-series.ipynb` (not in the analysis plan; added 2026-12-06 with Annika's approval) · Created 2026-12-06*

## Hypothesis
The value one year earlier carries information beyond the weekday × month pattern, mainly for rolls. Residual autocorrelation at lag 364 on the training years: rolls 0.23, bread 0.05, both above the simulated chance range. It is the only sales feature that is allowed on every day under the M−1 rule. It can also be computed for the Kaggle year, which bears on the open question "Kaggle submission vs monthly setting".

## Change
Calendar regression from card 2 **with vs without** one year-ago input. Either `lag_364` (turnover on the same weekday 364 days earlier) or the average turnover of the same month one year earlier. Choose one version before the run and record which. Nothing else changes.

## Decision rule
Keep only if the validation MAPE for groups 1–5 together is at least 0.5 points lower (rule changed 2026-12-13: overall MAPE decides; the MAPE per group is reported, not required); otherwise drop.

*Minimum gain (Annika, 2026-12-08; team confirms): an improvement counts only if it is at least 0.5 MAPE points.*

## Checks
- **Stay green:** all earlier checks.
- **New:**
  - check 8: the year-ago date is on or before the last day of month M−1 for every row
  - the shift is by calendar days, not rows (a row shift across closed days gives a different value)
  - document how rows are treated whose year-ago day was closed.

## Blocked by
Card 2.
