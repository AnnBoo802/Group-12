# Card 2: Calendar regression (plan hypothesis 1)

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md), hypothesis 1 · Created 2026-12-06 · Updated 2026-12-13 for week 6 (Annika's choice: variables, target, trend; DECISIONS.md 2026-12-13)*

**Question of the week (operations manager):** how much better than "the usual for this weekday and month" (card 1) can we predict sales?

## Hypothesis
A linear regression on calendar inputs has a lower MAPE than the seasonal baseline (card 1) in every product group 1–5. It has the same weekday and season pattern per product group as card 1, and adds three things card 1 cannot do:
- a **year trend**, which may correct card 1's level bias (validation: rolls +10.6 %, cakes +7.9 % too high, because card 1 averages years before the 2015/16 drop);
- **holiday flags**: on the training years the day before a holiday is about +25 %, the day after about +12 %, and an open holiday looks like a Sunday (CANVAS block 2, H2);
- **Kiel Week**: about +15 % on the training years, most for croissants and rolls (H3).

## Change
Model: seasonal baseline → linear regression (ordinary least squares), fitted on the training years only (2013-07-01 – 2017-07-31). This is also the course's required linear-regression model; it goes into `3_Model/`, not `2_BaselineModel/` (card 1 is the baseline).

**Target:** log(turnover). Effects are then percentages, and a forecast back-transformed with exp() is always above 0. MAPE and MAE are computed on turnover after back-transforming.

**Inputs** (all known the evening before, and for every Kaggle test ID):
1. weekday × product group (one-hot, Monday–Sunday)
2. month × product group (one-hot): each group keeps its own season, as in card 1
3. year trend: one straight line over time (years since 2013-07-01), the same for all groups, fitted on training and extended into the validation and test years
4. holiday flags, Schleswig-Holstein, computed from fixed dates and Easter (`dateutil.easter`): open holiday, day before a holiday, day after a holiday ("before" and "after" by calendar day, not by row). Reformation Day (31 Oct) counts in 2017 and from 2018 on (permanent holiday in Schleswig-Holstein since 2018)
5. Kiel Week flag (0/1) × product group, from the course's `kiwo.csv` (covers 2013–2019)

No sales-based inputs and no weather: the Kaggle test year has no sales, and observed weather is not known in advance (CANVAS block 6).

**Outputs:**
- notebook `3_Model/card2_calendar_regression.ipynb`
- validation predictions `3_Model/predictions/card2_calendar_regression_validation.csv` (same 1,841 rows as card 1)
- Kaggle file `data/kaggle/submission_card2_calendar_regression.csv` (gitignored; same model, fitted on the training years only, as for card 1)
- the coefficients that matter, in plain words (e.g. "Sunday: rolls +34 % vs Monday"), without causal claims

## Decision rule
*Rule changed on 2026-12-13, after this card was run: from now on the overall MAPE of groups 1–5 decides (DECISIONS.md). The rule below is the one card 2 was judged by.*

Adopt as main model if the validation MAPE is lower than the seasonal baseline in **each** of groups 1–5 **and** at least 0.5 points lower for groups 1–5 together; otherwise keep the seasonal baseline and report why. Compared on the same 1,841 validation rows as card 1. Seasonal bread (6) is reported separately. Report MAE and the bias per group next to card 1, and whether the trend reduced card 1's bias for rolls and cakes.

*Minimum gain (Annika, 2026-12-08; team confirms): an improvement counts only if it is at least 0.5 MAPE points.*

Two verdicts go into the log entry and DECISIONS.md: **forecast** adopted / rejected (by this rule) and **finding** accept / redo / drop (from `/review-results`). Many first linear models lose to the baseline; that is a result, not a failure.

## Checks
- **Stay green:** all checks from card 1 (checks 1–11).
- **New:**
  - holidays: the computed list matches the fixed dates + Easter; 36 public holidays in the training years; Reformation Day in 2017 and from 2018, not in 2013–2016
  - no sales on 2018-10-31 in the Kaggle test file is consistent with the holiday list (the bakery is closed on it)
  - one-hot inputs: exactly one 1 per row in each block (weekday × group, month × group)
  - no observed weather and no sales-based column in the feature set
  - the model, the trend origin and every encoder are fitted on training rows only (changing validation sales does not change the coefficients)
  - validation predictions: 1,841 rows, same IDs as card 1, none missing, all above 0
  - Kaggle file: same checks as check 11 (IDs and order of `sample_submission.csv`, no gaps, all above 0)

## Blocked by
Card 1 (done 2026-12-08).
