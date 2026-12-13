# Card 7: Published inflation (plan hypothesis 6)

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md), hypothesis 6 · Created 2026-12-06*

## Hypothesis
The latest quarterly inflation published before the planning day adds little. On the training years the hold-out MAPE went from 11.09 % to 11.02 %, and inflation overlaps with the time trend (CANVAS block 2, H7).

## Change
Calendar regression from card 2 **with vs without** published quarterly inflation, from `data/external/inflation_germany_quarterly.csv`, using the latest quarter with `available_from` ≤ planning day. Nothing else changes.

## Decision rule
Keep only if the validation MAPE for groups 1–5 together is at least 0.5 points lower (rule changed 2026-12-13: overall MAPE decides; the MAPE per group is reported, not required); otherwise drop.

*Minimum gain (Annika, 2026-12-08; team confirms): an improvement counts only if it is at least 0.5 MAPE points.*

## Checks
- **Stay green:** all earlier checks.
- **New:**
  - every row gets the latest quarter with `available_from` ≤ its planning day
  - no row uses the quarter that contains its own month
  - no missing inflation values after the join.

## Blocked by
Card 2.
