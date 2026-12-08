# Card 3: Holiday flags (plan hypothesis 2)

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md), hypothesis 2 · Created 2026-12-06*

## Hypothesis
Flags for an open public holiday, the day before and the day after a public holiday (Schleswig-Holstein) lower the error on those days. On the training years: day before about +25 %, day after about +12 %, an open holiday looks like a Sunday (CANVAS block 2).

## Change
Calendar regression from card 2 **with vs without** the three holiday flags; nothing else changes.

## Decision rule
Keep the flags if the validation MAPE on holiday-related days is at least 0.5 points lower **and** the overall MAPE is not higher. Report the number of holiday-related validation days (small sample).

*Minimum gain (Annika, 2026-12-08; team confirms): an improvement counts only if it is at least 0.5 MAPE points.*

## Checks
- **Stay green:** all earlier checks.
- **New:**
  - the holiday dates match a list computed independently from fixed dates and Easter (`dateutil.easter`)
  - each flag is 0/1
  - "day before" and "day after" refer to calendar days, not rows.

## Blocked by
Card 2.
