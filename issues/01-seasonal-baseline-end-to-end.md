# Card 1: End-to-end seasonal baseline

**Status: done 2026-12-08** (validation run 2026-12-06, Kaggle file 2026-12-08; see experiments/LOG.md).

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md) (GitHub issue #2) · Created 2026-12-06*

## Hypothesis
A complete, narrow pipeline runs from the raw data to a prediction file with every checkpoint green. Its seasonal baseline is the reference every later card must beat. Because the baseline averages all four training years, it may sit above the latest level (rolls: training average 11 % above 2016/17, bread 4 %; see `1_DatasetCharacteristics/annika-time-series.ipynb`). We expect it to over-forecast rolls on the validation year.

## Change
First run, so there is no previous best. The steps:
1. Load sales.
2. Split by time: training 2013-07-01 – 2017-07-31, validation 2017-08-01 – 2018-07-31.
3. Fit the seasonal baseline on training data only: average turnover per product group × weekday × month.
4. Predict every validation row (1,841).
5. Compute MAPE and MAE per product group 1–5, with seasonal bread (6) separately, plus the bias (average over- or under-forecast) per group.
6. Write the validation prediction file.
7. Write the Kaggle prediction file: the baseline fitted on the training years only predicts every test ID of `data/kaggle/test.csv` (1,830 IDs, 2018-08-01 – 2019-07-30). Same format as `data/kaggle/sample_submission.csv` (`id`, `Umsatz`). It stays in the gitignored `data/kaggle/` folder (competition rules, DECISIONS.md 2026-12-06).

## Decision rule
Reference run, so nothing is adopted or rejected. Done when:
- both prediction files exist (validation, Kaggle),
- MAPE, MAE and bias per group are recorded in `experiments/LOG.md` and CANVAS block 9,
- the baseline MAPE is stored as the "recorded known result" for checkpoint 6.

The bias per group answers the open question about the baseline's level (CANVAS, open questions).

## Checks
- **Stay green:** checks 1–5 (`checks/test_raw_data.py`, `checks/test_join.py`).
- **New:**
  - check 6 (second part): no prediction for a closed day
  - check 7: split boundaries
  - check 8: M−1 rule
  - check 9: the baseline is fitted on training data only
  - check 10: weekday order in outputs
  - checkpoint 5: 1,841 predictions, none missing, all above 0
  - checkpoint 6: MAPE computed on validation rows only; the recorded baseline MAPE reproduces.
  - Kaggle file (added 2026-12-08): exactly one prediction per test ID, no missing and no extra IDs, all above 0, columns `id`, `Umsatz` as in the sample submission. Skipped with a clear message when `data/kaggle/test.csv` is not on the laptop (it is not in the repository).

## Blocked by
None (can start immediately).
