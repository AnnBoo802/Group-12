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
