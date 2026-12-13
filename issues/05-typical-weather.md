# Card 5: Typical weather (plan hypothesis 4)

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md), hypothesis 4 · Created 2026-12-06*

## Hypothesis
Typical weather, known in advance, adds little: typical temperature or typical rain share per calendar week, computed from the training years. On the training years the typical rain share added nothing (CANVAS block 2, H6).

## Change
Calendar regression from card 2 **with vs without** typical temperature and typical rain share per calendar week; nothing else changes.

## Decision rule
Keep only if the validation MAPE for groups 1–5 together is at least 0.5 points lower (rule changed 2026-12-13: overall MAPE decides; the MAPE per group is reported, not required). Otherwise the main result uses no weather, which resolves the open question "no weather vs typical weather" (team confirms).

*Minimum gain (Annika, 2026-12-08; team confirms): an improvement counts only if it is at least 0.5 MAPE points.*

## Checks
- **Stay green:** all earlier checks.
- **New:**
  - typical values are computed from training dates only (changing validation weather must not change them)
  - one value per calendar week
  - no observed weather enters the features.

## Blocked by
Card 2.
