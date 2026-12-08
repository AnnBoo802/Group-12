# Card 2: Calendar regression (plan hypothesis 1)

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md), hypothesis 1 · Created 2026-12-06*

## Hypothesis
A linear regression on calendar inputs has a lower MAPE than the seasonal baseline in every product group 1–5. The inputs are weekday × product group, month, a year trend, public-holiday flags and Kiel Week. Training analyses (CANVAS block 2, H2, H3, H5) show strong calendar effects. A year trend may also absorb part of the level drop of 2015/16.

## Change
Model: seasonal baseline → linear regression with the calendar inputs above. It is fitted on training data only and keeps the inputs the plan defines for hypothesis 1. This is also the course's required linear-regression baseline.

## Decision rule
Adopt as main model if the validation MAPE is lower than the seasonal baseline in **each** of groups 1–5 **and** at least 0.5 points lower for groups 1–5 together; otherwise keep the seasonal baseline and report why. Seasonal bread (6) is reported separately. *(The plan marks this threshold as an agent proposal; the team confirms it before the validation run.)*

*Minimum gain (Annika, 2026-12-08; team confirms): an improvement counts only if it is at least 0.5 MAPE points.*

## Checks
- **Stay green:** all checks from card 1.
- **New:**
  - holidays: 36 public holidays in the training years, Reformation Day only in 2017
  - one-hot inputs: exactly one 1 per row
  - no observed weather in the feature set
  - every scaler or encoder is fitted on training rows only

## Blocked by
Card 1.
