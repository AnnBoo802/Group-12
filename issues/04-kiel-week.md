# Card 4: Kiel Week, removal test (plan hypothesis 3) · Thomas

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md), hypothesis 3 · Created 2026-12-06 · Rewritten 2026-12-13 for week 6 by Thomas (removal test on card 2; DECISIONS.md 2026-12-13)*

## Hypothesis
Kiel Week goes with higher turnover: about +15 % on the training years, most for croissants and rolls (CANVAS block 2, H2). Card 2 contains Kiel Week × product group and learned croissants +27 %, rolls +22 %, bread +10 % on the training years. If these inputs earn their place, removing them should raise the error on the Kiel Week days of the validation year.

## Change
Card 2 ([02-calendar-regression.md](02-calendar-regression.md), `bakery/calendar_regression.py`) **without** Kiel Week × product group: 5 inputs removed (groups 1–5; seasonal bread has no row during Kiel Week). Nothing else changes. No change to the shared code: the model gets an empty list of Kiel Week dates, so the Kiel Week columns are all 0 and are left out.

**Sample sizes:** 36 Kiel Week days in the training years (4 Kiel Weeks, 178 rows in groups 1–5); **9 days** in the validation year (one Kiel Week, 2018-06-16 – 06-24, 45 rows in groups 1–5).

**Outputs:**
- notebook `3_Model/card4_kiel_week_removal.ipynb`
- validation predictions `3_Model/predictions/card4_kiel_week_removal_validation.csv` (same 1,841 rows as cards 1 and 2)
- Kaggle file `data/kaggle/submission_card4_kiel_week_removal.csv` (gitignored; fitted on the training years only). Uploaded to Kaggle by hand later, by the team.

## Decision rule
Compared with **card 2** (the best linear card so far), on the same 1,841 validation rows:

**Keep Kiel Week** in the model if card 2 (with Kiel Week) is **at least 0.5 points better** than the version without it on the **9 Kiel Week days** (45 rows, groups 1–5) **and** not worse for groups 1–5 together. Otherwise **drop** Kiel Week (the simpler model).

*Minimum gain (Annika, 2026-12-08); overall MAPE rule (2026-12-13): cards 3 and 4 keep their own measure, DECISIONS.md.*

**Report next to it:**
- card 1 (seasonal baseline, groups 1–5 together 21.03 %), as the week-6 task asks;
- MAPE, MAE and bias per group, overall and on the Kiel Week days;
- the Kiel Week result as a **single case** (one Kiel Week in the validation year).

Whether a linear card replaces card 1 as the team's forecast is decided in the team call, not by this card.

Two verdicts go into the log entry: **forecast** keep / drop Kiel Week (by this rule) and **finding** accept / redo / drop (from `/review-results`).

## Checks
- **Stay green:** all earlier checks (`uv run python -m pytest checks`), including card 2's.
- **New:**
  - the validation year has exactly 9 Kiel Week dates
  - the model without Kiel Week has no Kiel Week column, and all its other columns are the same as card 2's
  - the model is fitted on training rows only (it refuses validation rows; changing validation sales does not change the coefficients)
  - validation predictions: 1,841 rows, same IDs as card 1, none missing, all above 0
  - Kaggle file: the IDs and order of `sample_submission.csv`, columns `id`, `Umsatz`, no gaps, all above 0 (as check 11)

## Blocked by
Card 2 (done 2026-12-13). Independent of card 3.
