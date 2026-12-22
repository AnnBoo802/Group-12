# Card 10: Level fix, three replacements for card 2's trend · Thomas

*Labels: `experiment`, `ready-for-agent` · Created 2026-12-19 by Thomas (agent draft) · Follows the card 3 Kaggle diagnosis (experiments/LOG.md, 2026-12-15) and the open question on trend handling (CANVAS, open questions)*

## Hypothesis
Card 3 is the best linear card on validation (groups 1–5: 17.19 %), but on Kaggle it scored 0.23969, worse than card 1 (0.19990). The diagnosis of 2026-12-15 found the most likely cause: card 2's year trend (−4.4 % per year) keeps pulling the forecast down, while sales per opening day had stopped falling after 2015/16 (995 / 980 / 1,001 in 2015/16 – 2017/18). The further ahead the forecast, the larger the error: about 17 % too low in the Kaggle year. Replacing the trend with an input that does not keep falling should cost little on the validation year and help most in the Kaggle year.

## Change
Card 3 ([03-holiday-flags.md](03-holiday-flags.md): card 2 + one open-holiday flag per product group) with **only the trend changed**, in three variants. Everything else stays: log(turnover), weekday × group, month × group, the open-holiday flag per group, the shared day-before and day-after flags, Kiel Week × group, fitted on the training years only (2013-07-01 – 2017-07-31).

| Variant | Trend input | New fit needed? |
|---|---|---|
| **A Frozen trend** | card 3's trend, but held at its value on the last training day for every later day | no: the same coefficients as card 3; only forecasts after training change |
| **B Price level instead of the trend** | log of the consumer price index (CPI, 2020 = 100) of the latest quarter **published before the planning day** (`available_from` ≤ planning day, `data/external/inflation_germany_quarterly.csv`). The level, not the inflation rate: a rate cannot carry the sales level. | yes |
| **C Recent level** | no trend; then one level correction per product group: the average log error of the trend-free fit on the **last training year** (2016-08-01 – 2017-07-31), added to every forecast | yes (fit without trend) |

Planning day (CANVAS block 6): for a day in month M+1, the 1st of month M. Variant C uses training sales only, so the M−1 rule holds for every validation and test day.

**Outputs:**
- shared code: option `trend` (`"linear"` default = card 3 unchanged, `"frozen"`, `"cpi"`, `"none"`) and option `recent_level` in `bakery/calendar_regression.py`
- notebook `3_Model/card10_level_fix.ipynb`
- validation predictions `3_Model/predictions/card10_level_fix_validation.csv` (same 1,841 rows as cards 1–3, one column per variant)
- Kaggle files are not written on this laptop (no `data/kaggle/`); the notebook writes them when the files are there.

## Decision rule
Compared with **card 3** (best linear card) on the same 1,841 validation rows, by the team's overall rule (DECISIONS.md, 2026-12-13):

**Adopt** a variant if its validation MAPE for **groups 1–5 together** is **at least 0.5 points lower** than card 3's (17.19 %). If more than one variant passes, take the one with the lowest MAPE. Otherwise reject all three; card 3 stays as it is.

**Expected:** the validation year directly follows training and had a flat level, so the three variants will probably differ by little there (the frozen trend was already measured at 17.01 %, 0.18 points better: below the minimum gain). The validation year can hardly show the problem this card targets. That is why the following is **reported next to the verdict**:
- **Gap test** (from the diagnosis): fit on 2013-07-01 – 2016-07-31, evaluate on 2017-08-01 – 2018-07-31, so the forecast lies a year ahead, as for Kaggle. Card 1 and card 3 on the same setting.
- **Kaggle-year level:** average forecast per day (groups 1–5) for 2018-08-01 – 2019-07-31 next to ≈ 1,001 (actual 2017/18) and card 1.
- MAPE, MAE and bias per group; card 1 (21.03 %) and card 3 (17.19 %).

*Agent proposal, team decides:* whether the gap test should count in the verdict (e.g. "not worse than card 3 on the gap test") is an open team question; until decided, only the rule above decides.

Whether a linear card replaces card 1 as the team's forecast is decided in the team call, not by this card. Two verdicts go into the log entry: **forecast** adopted / rejected (by this rule) and **finding** accept / redo / drop (from `/review-results`).

**Limits:** one validation year; the gap test is one more year, not an independent sample. Variant B rests on how the CPI rose over four training years (1.5 % – 0.3 % per year); its coefficient mixes price effects with anything else that moved with time. Variant C uses one year for the level, so one unusual year moves it.

## Checks
- **Stay green:** all earlier checks (`checks/`).
- **New** (`checks/test_level_fix.py`):
  - with the default options the shared code gives card 3's coefficients and validation predictions **exactly**
  - A: same coefficients as card 3; same forecasts on training days; after the last training day the trend input stays at its last value
  - B: every row gets the latest quarter with `available_from` ≤ its planning day; no row uses the quarter that contains its own month or a later one; no missing value
  - C: the level correction uses training rows of the last training year only (changing validation sales does not change it); no trend input
  - all variants refuse validation rows in `fit`
  - prediction file: card 1's 1,841 IDs, none missing, all above 0, matches the shared code
  - recorded MAPE per variant reproduces

## Blocked by
Card 3 (done 2026-12-13).

## Verdicts (2026-12-22)
Run 2026-12-19: see `experiments/LOG.md` (Card 10 Level fix) for all numbers.
- **Forecast: rejected** (all three variants) by the rule above: best gain 0.23 points (C), at least 0.5 needed. Unchanged.
- **Finding: accept** (`/review-results`, two independent reviewers, 2026-12-22). Every number reproduces, no leakage; bootstrap A − card 3 −0.18 points (95 % interval −0.32 to −0.03). Review details in the log entry and DECISIONS.md 2026-12-22.
- **Kaggle (A):** public score **0.21108** (2026-12-22) vs card 3 0.23969 and card 1 0.19990.
- **Team choice:** A stays the linear model (DECISIONS.md 2026-12-19 and 2026-12-22; Thomas, for confirmation in the team call). **A is also the team's forecast** from 2026-12-22, replacing card 1 by the adoption rule (validation 17.01 % vs 21.03 %; DECISIONS.md 2026-12-22, for confirmation in the team call).
