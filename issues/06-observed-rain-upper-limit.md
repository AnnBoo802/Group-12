# Card 6: Observed rain × season as an upper limit (plan hypothesis 5)

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md), hypothesis 5 · Created 2026-12-06*

## Hypothesis
If the weather were known exactly, a rain flag × season would lower the error a little, mainly in winter and for bread. On the training years winter rain lowered sales by −5.3 %, and bread reacted most (CANVAS block 2, H6). Observed weather is **not known** on the planning day.

## Change
Calendar regression from card 2 **plus** observed rain × season (winter, spring, summer, autumn), as a separate run. Rain = WMO rain, drizzle or shower codes; a missing code is its own category (DECISIONS.md).

## Decision rule
**Never adopted** into the main forecast. Reported as an upper limit: "if the weather were known exactly, the error would fall by … percentage points".

## Checks
- **Stay green:** all earlier checks.
- **New:**
  - the run is labelled "upper limit" in the log and in every output
  - the main pipeline's feature set still contains no observed weather
  - the 16 rows without weather are handled as documented (not dropped silently).

## Blocked by
Card 2.
