# Card 4: Kiel Week (plan hypothesis 3)

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md), hypothesis 3 · Created 2026-12-06*

## Hypothesis
Kiel Week raises turnover: about +15 % on the training years, most for croissants and rolls (CANVAS block 2, H2). A Kiel Week flag, also × product group, lowers the error on Kiel Week days.

## Change
Calendar regression from card 2 **with vs without** the Kiel Week flag (and its interaction with product group); nothing else changes.

## Decision rule
Keep if the overall validation MAPE is not worse. Report the MAPE on the 9 Kiel Week days of the validation year as a **single case** (one Kiel Week).

## Checks
- **Stay green:** all earlier checks.
- **New:** the Kiel Week flag is 0/1, with exactly 9 Kiel Week dates in the validation year.

## Blocked by
Card 2.
