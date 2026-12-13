# Card 3: Open-holiday flag per product group (plan hypothesis 2) · Thomas

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md), hypothesis 2 · Created 2026-12-06 · Rewritten 2026-12-13 for week 6 by Thomas (card 2 plus one change; DECISIONS.md 2026-12-13)*

## Hypothesis
On a public holiday when the bakery is open, product groups move in **opposite** directions. On the training years an open holiday looks like a Sunday: bread −45 %, rolls +65 %, croissants +67 %, confectionery +78 % (CANVAS block 2, H5). Card 2 gives the open-holiday flag **one** effect for all groups (+30 % on the training years), so it should forecast too much bread and too few rolls on these days. A separate open-holiday effect per product group should lower the error on holiday-related days.

## Change
Card 2 ([02-calendar-regression.md](02-calendar-regression.md), `bakery/calendar_regression.py`) **plus one change**: the shared flag `holiday_open` is **replaced** by an open-holiday flag **per product group** (groups 1–5; seasonal bread has no row on any open holiday). That is 5 columns instead of 1, so **4 more inputs**. Replacing, not adding: the shared flag is the sum of the per-group flags, so keeping both would describe the same thing twice.

Everything else stays as in card 2: log(turnover), weekday × group, month × group, one year trend, the **shared** flags for the day before and the day after a holiday, Kiel Week × group, fitted on the training years only (2013-07-01 – 2017-07-31).

Only the open-holiday flag is split, not the day before and the day after: it is the effect H5 found most clearly, and 4 inputs instead of about 14 keep the risk of fitting chance patterns (overfitting) low.

**Sample sizes** (calendar days, counted 2026-12-13):

| | Training years | Validation year |
|---|---|---|
| Open holiday | 17 days | **3 days** (2017-10-03, 2018-04-02, 2018-05-10) |
| Day before a holiday | 31 days | 9 days |
| Day after a holiday | 32 days | 9 days |
| Holiday-related days (any of the three) | 80 days | **21 days** (105 rows in groups 1–5) |

**Outputs:**
- notebook `3_Model/card3_open_holiday_by_group.ipynb`
- validation predictions `3_Model/predictions/card3_open_holiday_by_group_validation.csv` (same 1,841 rows as cards 1 and 2)
- Kaggle file `data/kaggle/submission_card3_open_holiday_by_group.csv` (gitignored; fitted on the training years only, as cards 1 and 2). Uploaded to Kaggle by hand later, by the team.
- the open-holiday effect per group in plain words (e.g. "open holiday: bread −x %, rolls +y %"), as associations, not causes

## Decision rule
Compared with **card 2** (the best linear card so far), on the same 1,841 validation rows:

**Adopt** the open-holiday flag per group if the validation MAPE on the **21 holiday-related days** (105 rows, groups 1–5) is **at least 0.5 points lower** than card 2's **and** the MAPE for groups 1–5 together is **not higher** than card 2's (17.50 %). Otherwise reject and keep card 2's shared flag.

*Minimum gain (Annika, 2026-12-08); overall MAPE rule (2026-12-13): cards 3 and 4 keep their own measure, DECISIONS.md.*

**Report next to it:**
- card 1 (seasonal baseline, groups 1–5 together 21.03 %), as the week-6 task asks;
- MAPE, MAE and bias per group, overall and on the holiday-related days;
- the MAPE on the 3 open holidays separately (single cases);
- the number of days per flag.

Whether a linear card replaces card 1 as the team's forecast is decided in the team call, not by this card.

Two verdicts go into the log entry: **forecast** adopted / rejected (by this rule) and **finding** accept / redo / drop (from `/review-results`).

**Limit:** the per-group open-holiday effects rest on 17 training days each, and the validation year has only 3 open holidays. The verdict on the 21 holiday-related days is mostly about the days before and after, which this card does not change, so a small difference is expected.

## Checks
- **Stay green:** all earlier checks (`uv run python -m pytest checks`), including card 2's.
- **New:**
  - with the new option switched off, the shared code gives card 2's coefficients and validation predictions **exactly** (card 2 is not changed by this card)
  - for every row, the per-group open-holiday flags add up to card 2's shared `holiday_open` flag
  - each flag is 0/1, and at most one per-group open-holiday flag is 1 per row
  - the validation year has 21 holiday-related days and 3 open holidays; the training years 17 open holidays
  - the model is fitted on training rows only (it refuses validation rows; changing validation sales does not change the coefficients)
  - validation predictions: 1,841 rows, same IDs as card 1, none missing, all above 0
  - Kaggle file: the IDs and order of `sample_submission.csv`, columns `id`, `Umsatz`, no gaps, all above 0 (as check 11)

## Blocked by
Card 2 (done 2026-12-13).
