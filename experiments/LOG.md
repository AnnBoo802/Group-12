# Experiment log

One entry per run that counts. Never delete entries; mark superseded ones.

<!--
## YYYY-MM-DD: <card id> <short title>
**Change vs. previous best:** <one line>
**Data / features:** <version or commit>
**Config / seed(s):** <...>
**Validation result:** <metric overall> (baseline: <metric>)
**By segment:** <metric per relevant group>
**Checks:** all passing / <which failed>
**Verdict:** adopted / rejected / inconclusive, with reason
**Commit:** <sha>
-->

## 2026-12-06: Card 1 Seasonal baseline, end to end
**Change vs. previous best:** first run (reference).
**Data / features:** `umsatzdaten_gekuerzt.csv`. Training 2013-07-01 – 2017-07-31 (7,493 rows), validation 2017-08-01 – 2018-07-31 (1,841 rows). Baseline = training average per product group × weekday × month (447 combinations; `bakery/baseline.py`). Notebook `2_BaselineModel/seasonal_baseline.ipynb`; predictions in `2_BaselineModel/predictions/seasonal_baseline_validation.csv`.
**Config / seed(s):** none (deterministic).
**Validation result:** MAPE groups 1–5 together 21.0 % (this is the baseline).
**By segment:**
- MAPE per group: bread 19.9 %, rolls 18.9 %, croissants 21.0 %, confectionery 25.7 %, cakes 19.7 %; seasonal bread 54.3 % (56 days, thin baseline cells).
- Bias: rolls +10.6 %, cakes +7.9 % (each too high in 11 of 12 months), bread −3.8 %, croissants +1.6 %, confectionery +1.9 %.
- Weekday: Sunday 23.4 %, Friday 17.8 %.
- Observations: Easter 2018 (1 April) leaves bread −21.7 % in March and +18.5 % in April; confectionery February +47 %.
**Checks:** all passing (27). New: checks 6 (forecast part), 7, 8 (rule and guard), 9 (baseline), 10, and plan checkpoints 5–6 (`checks/test_split_and_planning.py`, `checks/test_baseline.py`). The recorded MAPE per group is now a check.
**Team comparison (2026-12-06 call):** every team member built card 1 on their own laptop without committing. All had the same checks passing and about the same validation score (groups 1–5 ≈ 21.0 %). Annika's build is committed as the agreed version.
**Not yet done:** the prediction file in the Kaggle format. The Kaggle test file (`data/kaggle/test.csv`, gitignored) has not been downloaded yet; the Kaggle check and file follow in a separate commit.
**Verdict:** adopted as the reference. The level bias for rolls and cakes is an open team question (CANVAS, open questions).
**Commit:** the commit that adds this entry.

## 2026-12-06: (no card) Descriptive time series of bread and rolls (Annika)
**Change vs. previous best:** none. Descriptive analysis, not a model run; recorded because it was reviewed with `/review-results`.
**Data / features:** `umsatzdaten_gekuerzt.csv`, product groups 1 + 2, training years 2013-07-01 – 2017-07-31 only. Notebook `1_DatasetCharacteristics/annika-time-series.ipynb`.
**Config / seed(s):** chance-level simulation with 300 runs, seed 2026.
**Validation result:** not applicable (no forecast, no metric; validation and test years not used).
**By segment:** bread vs rolls throughout:
- Trend: one drop in 2015/16 (−10.7 % / −12.4 %); after that bread is level and rolls are at −4.1 %.
- Sunday: bread 60 %, rolls 134 % of the average day.
- Lag 364: bread 0.47, rolls 0.77; residual after weekday × month 0.05 / 0.23, both above the simulated chance range.
**Checks:** all passing. In-notebook asserts against outside facts: 1,819 opening days in the full data; 1,462 in training; training ends the day before validation starts; hand-counted lag-rule cases including the leap year; a lag-7 calendar shift across Easter 2016.
**Verdict:** accepted by Annika after two review rounds (6 blocking findings fixed, all wording or interpretation; no numeric errors). Details in DECISIONS.md, 2026-12-06.
**Commit:** the commit that adds this entry.
