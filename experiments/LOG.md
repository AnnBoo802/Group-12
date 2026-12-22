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

## 2026-12-19: Card 12 Base network for the tuning cards (Thomas)
**Change vs. previous best:** model only: the course's reference network (normalisation layer → Dense 16 ReLU → Dense 16 ReLU → Dense 1, Adam lr 0.001, batch 32, mean squared error on standardised sales **in euros**) on exactly card 10 A's 113 inputs. Purpose: a debugged common base for the four lever cards (DECISIONS.md 2026-12-19, option B). Compared with card 10 A (best model) and card 1.
**Data / features:** `umsatzdaten_gekuerzt.csv`, `kiwo.csv`. Training 2013-07-01 – 2017-07-31 (7,493 rows), validation 1,841 rows. Card folder `3_Model/card-12-network-base/`: `network_base.py` (inputs, target scaling on training rows only, seed, model), notebook `card12_network_base.ipynb` (attempt 1: `card12_attempt1_batchnorm.ipynb`), predictions `card12_validation.csv` (one column per seed and their average), run log `runs.csv` (every run, every epoch).
**Config / seed(s):** seeds **0, 1, 2** (Python, NumPy, TensorFlow; deterministic operations). Early stopping on the validation loss, patience 20, best weights restored, at most 300 epochs. Compute budget 15 runs, all used (1–6 attempt 1, 7–8 interrupted, 9–12 debug, 13–15 final). TensorFlow 2.21.0 in a temporary x64 environment (local only; `.venv`, `pyproject.toml`, `uv.lock` unchanged).
**Change during debugging (before any final run):** attempt 1 with the course's `BatchNormalization` failed step 6: best validation MAPE 26.61 % (epoch 2), then up to 32 %. Diagnosis (run 6): error on its own training rows 0.11 in training mode but 0.84 in forecasting mode, because batch statistics of the sparse 0/1 inputs differ from the long-run ones. Replaced by a fixed `Normalization` layer adapted once on the training rows (Thomas; DECISIONS.md). Runs 7–8 stopped at step 3 (starting loss 3.23 with seed 0 > threshold 2; rare 0/1 inputs become values up to 25); network kept, threshold set to < 5 with this reason ("small factor" defined in DECISIONS.md), run log now written after every run (Thomas).
**Debug sequence (redone, all passed):** (1) same seed → same curve; (2) batch matches dates and labels; (3) starting loss 3.23 / 1.33 / 1.30 (seeds 0 / 1 / 2); (4) card 1 21.03 %, card 10 A 17.01 %; (5) 32 rows: loss 2.73 → 0.0; (6) 300 epochs: training loss 0.121 → 0.103, validation loss lowest at epoch 17 (0.114), 0.125 at epoch 300, best MAPE 18.02 % (epoch 12). **Regime: mild overfitting.**
**Validation result:** groups 1–5, average of the three seeds' MAPE: **18.19 %** (seed 0: 18.06, seed 1: 18.11, seed 2: 18.41; best epochs 17, 30, 9; spread 0.36). Card 10 A 17.01 %, card 11 16.75 %, card 1 21.03 %.
**By segment:**

| Validation MAPE % | Bread | Rolls | Croissants | Confectionery | Cakes | Groups 1–5 | Seasonal bread |
|---|---:|---:|---:|---:|---:|---:|---:|
| Card 1 | 19.91 | 18.87 | 21.03 | 25.66 | 19.68 | 21.03 | 54.31 |
| Card 10 A | 18.53 | 11.89 | 17.51 | 23.53 | 13.62 | 17.01 | 46.68 |
| Card 11 | 18.33 | 11.25 | 17.44 | 22.40 | 14.33 | 16.75 | 53.80 |
| Seed 0 | 19.69 | 11.15 | 18.64 | 25.21 | 15.58 | 18.06 | 59.64 |
| Seed 1 | 20.81 | 11.10 | 18.98 | 25.03 | 14.62 | 18.11 | 57.67 |
| Seed 2 | 21.68 | 12.17 | 19.40 | 23.67 | 15.14 | 18.41 | 60.01 |
| **Card 12, average of 3 seeds** | 20.73 | 11.47 | 19.01 | 24.64 | 15.11 | **18.19** | 59.11 |
| Seed spread | 1.98 | 1.07 | 0.76 | 1.55 | 0.97 | 0.36 | 2.34 |

Only rolls are better than card 10 A (11.47 vs 11.89), by less than their seed spread (1.07). Not part of the rule: the averaged forecast of the three seeds gives 17.11 %.
**Checks:** all passing (117 with TensorFlow; 114 + 3 skipped without). New in `checks/test_network_base.py`: no imports from other card folders; inputs = card 10 A's design; target scaling on training rows only; validation turnover does not change the inputs; layers Normalization / 16 / 16 / 1 with fixed normalisation; same seed → same start weights; run log within budget; final runs follow the stopping rule; prediction file; recorded MAPE per seed reproduces; known limit pinned; Kaggle file format.
**Kaggle:** `data/kaggle/submission_card12_network_base.csv` (average of the three seeds, 1,830 IDs, gitignored), 949 per opening day for groups 1–5. Uploaded 2026-12-19 by ThomasWy9: public score **0.21768** (card 11: 0.22017, card 1: 0.19990).
**Limits:** the network adds effects in euros and can forecast **below 0 €**: validation ID 1710306 (seasonal bread, 2017-10-30, actual 64.6 €, average forecast −46.6 €) and Kaggle ID 1810031 (bread, 2018-10-03, −12.3 €); no effect on groups 1–5 (seasonal bread row), ≈ 1.3 points for seasonal bread alone, ≈ 0.04 points over all rows. Kept unclipped (Thomas, option A), so the base stays as debugged; a log target is a candidate for the inputs lever. Stopping epoch chosen on the validation year, so 18.19 % is slightly optimistic (lowest possible MAPE per seed 0.04–0.27 points lower). One validation year; seeds show the spread from the random start only.
**Review (`/review-results`, 2026-12-19, two independent reviewers):**
- Validity: no blocking finding. Same 1,841 rows and IDs as cards 1 and 10 A; actual sales match the raw data; every reported number reproduces; no leakage (inputs known in advance, Normalization layer and target scaling fitted on training rows only). Bootstrap over validation days (5,000 resamples): card 12 minus card 10 A +1.18 points, 95 % interval +0.68 to +1.66; averaged forecast minus card 10 A +0.10 [−0.38, +0.58]. Per month no single month drives the result. Both debugging changes were made before the final runs and have a diagnosed reason. Fixed: the recorded-MAPE check now scores against the raw sales; the effect of the negative forecast is stated per measure.
- Question: rule applied as written; "mild overfitting" supported; numbers consistent across card, log, canvas and notebook. Blocking: the notebook claimed both debugging changes were in DECISIONS.md, but the starting-loss threshold change was only on the card → sentence corrected. Fixed: leftover "BatchNormalization" wording in canvas, card and DECISIONS; limits completed in card and notebook. Open for the team: confirm the fixed Normalization base, and the rule for when a lever card beats the base (0.5-point minimum gain or more than the seed spread; reporting the bootstrap interval).
- Both recommend: **accept**.
**Verdict:** forecast **not better than card 10 A** by the card's rule (18.19 % > 16.51 %, 1.18 points worse); card 10 A stays the best model. As decided in advance, card 12 is the **base for the lever cards: 18.19 %, seed spread 0.36 points**. Finding: **accept** (Thomas, 2026-12-19; both reviewers recommended accept; DECISIONS.md).
**Commit:** the commit that adds this entry.

## 2026-12-19: Kaggle public scores of all submissions so far
Copied from the team's Kaggle submissions page on 2026-12-19 (public score, MAPE as a fraction; lower is better).

| Submission file | Card | Submitted by | Kaggle score |
|---|---|---|---:|
| `submission_seasonal_baseline.csv` | 1 Seasonal baseline | Ann Boo | 0.19990 |
| `submission_card10_frozen_trend.csv` | 10 A Frozen trend (added 2026-12-22) | ThomasWy9 | 0.21108 |
| `submission_published_inflation.csv` | 7 Published inflation | Syed Aqib Ali Zaidi | 0.21390 |
| `submission_card12_network_base.csv` | 12 Base network for tuning | ThomasWy9 | 0.21768 |
| `submission_card11_neural_network.csv` | 11 Neural network | ThomasWy9 | 0.22017 |
| `submission_thomas_open_holiday_by_group.csv` | 3 Open-holiday flag per group | ThomasWy9 | 0.23969 |
| `submission_card6_observed_rain_upper_limit.csv` | 6 Observed rain (upper limit) | Prashant Kalathoki | 0.24057 |
| `submission_card2_annikas_choice.csv` | 2 Calendar regression | Ann Boo | 0.24179 |
| `submission_card5_typical_weather.csv` | 5 Typical weather | Prashant Kalathoki | 0.24184 |
| `submission_card9_year_ago.csv` | 9 Year-ago value | Ann Boo | 0.25373 |

## 2026-12-19: Card 11 Neural network on card 10 A's inputs (Thomas)
**Change vs. previous best:** model only: a dense network (64 → 32 → 1, ReLU, Adam, mean squared error on standardised log turnover) instead of the linear regression, on exactly card 10 A's 113 inputs. Compared with card 10 A (best linear card) and card 1.
**Data / features:** `umsatzdaten_gekuerzt.csv`, `kiwo.csv`. Training 2013-07-01 – 2017-07-31 (7,493 rows), validation 1,841 rows. Code: `bakery/network.py` (inputs, scaling on training rows only, seed, model); notebook `3_Model/card11_neural_network.ipynb`; predictions `3_Model/predictions/card11_neural_network_validation.csv` (one column per seed and their average); run log `experiments/card11_runs.csv` (15 runs, every epoch).
**Config / seed(s):** seeds **0, 1, 2** (Python, NumPy, TensorFlow; deterministic operations). Final version fixed after the debug sequence and before the run (Thomas): learning rate 0.0003, batch size 64, early stopping on the validation loss with patience 10 and the best epoch restored, at most 200 epochs, no dropout. TensorFlow 2.21.0 in a temporary x64 environment (emulation on Windows on ARM; local only, `.venv`, `pyproject.toml` and `uv.lock` unchanged).
**Debug sequence (all 8 steps passed):** (1) same seed → identical loss curve, seed 1 differs; (2) batch: 7,493 × 113, only the trend scaled, every row's weekday × group input matches its date, round trip error 8e-8; (3) initial loss 0.991 (≈ 1 expected); (4) constant forecast 58.07 % MAPE, card 10 A 17.01 % (training loss 0.111); (5) 32 rows: loss 0.88 → 0.0013 in 500 epochs, 30 of 32 rows fitted exactly, the other two differ only by 14 days of trend; (6) full training (lr 0.001, 150 epochs): training loss 0.449 → 0.0725; (7) learning rates up to 0.03 without spikes, 0.0001 slow, 0.1 jumps; (8) lr 0.0003, 200 epochs: validation loss lowest at epoch 31 (0.1215), then rises to 0.1325 while training loss falls 0.088 → 0.071. **Regime: overfitting.**
**Validation result:** groups 1–5, average of the three seeds' MAPE: **16.75 %** (seed 0: 16.73, seed 1: 16.57, seed 2: 16.95; best epochs 31, 36, 32). Card 10 A 17.01 %, card 1 21.03 %.
**By segment:**
- MAPE per group (average of seeds vs card 10 A): bread 18.33 vs 18.53, rolls 11.25 vs 11.89, croissants 17.44 vs 17.51, confectionery 22.40 vs 23.53, cakes 14.33 vs 13.62 (worse); seasonal bread 53.80 vs 46.68 (worse).
- Bias groups 1–5: seeds −4.8 / −5.6 / −5.5 %, card 10 A −5.5 %; per group the levels differ: confectionery −2.7 / −1.1 / −0.2 % (card 10 A −10.2 %), seasonal bread −0.3 / −0.9 / +7.2 % (card 10 A −15.1 %). MAE groups 1–5: 31.0 / 30.6 / 31.5 vs 31.8.
- Not part of the rule: the averaged forecast of the three seeds gives 16.44 %. The `prediction` column of the validation file **is** this averaged forecast, not the verdict's measure (average of the seeds' MAPE, fixed before the run).


| Validation MAPE % | Bread | Rolls | Croissants | Confectionery | Cakes | Groups 1–5 | Seasonal bread |
|---|---:|---:|---:|---:|---:|---:|---:|
| Card 1 | 19.91 | 18.87 | 21.03 | 25.66 | 19.68 | 21.03 | 54.31 |
| Card 10 A | 18.53 | 11.89 | 17.51 | 23.53 | 13.62 | 17.01 | 46.68 |
| Seed 0 | 18.51 | 11.47 | 17.40 | 22.09 | 14.19 | 16.73 | 53.47 |
| Seed 1 | 18.16 | 10.74 | 17.46 | 22.38 | 14.11 | 16.57 | 50.43 |
| Seed 2 | 18.32 | 11.54 | 17.46 | 22.74 | 14.71 | 16.95 | 57.50 |
| **Network, average of 3 seeds** | 18.33 | 11.25 | 17.44 | 22.40 | 14.33 | **16.75** | 53.80 |

**Checks:** all passing (103 with TensorFlow; 102 + 1 skipped without). New in `checks/test_neural_network.py` (13): inputs are card 10 A's design; only the trend is scaled; scaling statistics recomputed by hand from the training rows (and different from training + validation); validation turnover does not change the inputs; preparation refuses validation rows; final runs follow the early-stopping rule (lr 0.0003, patience 10, stop = best epoch + 10 or 200); target round trip and positive forecasts; same seed → same weights, other seed → other weights; run log has all three final seeds; prediction file (card 1's IDs, above 0, average column = mean of seeds); recorded MAPE per seed reproduces; Kaggle file format.
**Kaggle:** `data/kaggle/submission_card11_neural_network.csv` (average of the three seeds, 1,830 IDs, gitignored), 949 per opening day for groups 1–5 (card 10 A 946). Uploaded 2026-12-19 by ThomasWy9: public score **0.22017**.
**Limits:** the stopping epoch is chosen on the validation year, so 16.75 % is optimistic, by about 0.1 points judging from the run log (best vs. later epochs of the final runs); this can only make the rejection safer. One validation year; three seeds show the spread from the random start, not the uncertainty from the data. The card, the debug steps and the final run were done in one session without separate commits: the order "rule → debug → final settings → three-seed run" rests on the card's text and the team's word, not on git.
**Review (`/review-results`, 2026-12-19, two independent reviewers):**
- Validity: no blocking finding. All numbers reproduce from the CSV files; same 1,841 rows and IDs as cards 1 and 10 A; no leakage in the features, scaling on training rows only; early stopping on the validation year disclosed. Bootstrap over validation days: difference to card 10 A −0.26 points, 95 % interval −0.68 to +0.15; the 0.5-point gain is reached in 13 % of resamples; per month −2.3 to +2.1 points. Cakes worse in all three seeds; seasonal bread worse and unstable (50.4 – 57.5 %). Two partly circular checks → fixed (scaling statistics now recomputed by hand; new checks for the validation turnover and the early-stopping rule).
- Question: no blocking finding. Rule applied as written; 16.44 % handled honestly. Fixed in the notebook's Result: bias statement (overall similar, levels per group differ), answer to the card's hypothesis, plainer title, uncertainty and limits with numbers, note on the `prediction` column, Kaggle level still ≈ 5 % low.
- Both recommend: **accept**.
**Verdict:** forecast: **rejected** by the card's rule: average 16.75 % is above 16.51 %; gain over card 10 A 0.26 points, smaller than the spread between seeds (0.39) and within the bootstrap interval. Card 10 A stays the best model. Finding: **accept** (Thomas, 2026-12-19; both reviewers recommended accept, no blocking finding; DECISIONS.md). Next: tuning cards (step 9) after the team sets a compute budget.
**Commit:** the commit that adds this entry.

## 2026-12-19: Card 10 Level fix, three replacements for card 2's trend (Thomas)
**Change vs. previous best:** card 3 with only the year trend changed, in three variants: **A** trend frozen at the last training day (same fit); **B** log CPI of the latest quarter published before the planning day instead of the trend; **C** no trend plus one level correction per group from the last training year (2016-08-01 – 2017-07-31). Compared with card 3 (best linear card).
**Data / features:** `umsatzdaten_gekuerzt.csv`, `kiwo.csv`, `data/external/inflation_germany_quarterly.csv`. Training 2013-07-01 – 2017-07-31 (7,493 rows), validation 1,841 rows. Code: options `trend` and `recent_level` in `bakery/calendar_regression.py` (defaults = card 3 unchanged); notebook `3_Model/card10_level_fix.ipynb`; predictions `3_Model/predictions/card10_level_fix_validation.csv`.
**Config / seed(s):** none (deterministic, OLS). Card and decision rule written before the run (`issues/10-level-fix.md`). Run in a temporary environment with the `uv.lock` versions without TensorFlow (no TensorFlow build for Windows on ARM).
**Validation result:** groups 1–5: A **17.01 %**, B **17.45 %**, C **16.97 %** (card 3: 17.19 %, card 1: 21.03 %).
**By segment:**
- MAPE per group (card 3 → A / B / C): bread 19.26 → 18.53 / 19.87 / 17.70; rolls 11.63 → 11.89 / 11.59 / 11.98; croissants 17.94 → 17.51 / 18.38 / 17.89; confectionery 23.42 → 23.53 / 23.48 / 23.51; cakes 13.73 → 13.62 / 13.92 / 13.76; seasonal bread 46.43 → 46.68 / 46.50 / 53.30.
- Bias groups 1–5 (validation): card 3 −7.7 %, A −5.5 %, B −9.2 %, C −3.8 %; card 1 +5.9 %.
- Gap test (fit to 2016-07-31, evaluate the validation year; reported, not in the rule): card 1 22.63 %, card 3 18.23 %, A **17.76 %**, B 18.13 %, C 17.93 %; bias card 3 −10.9 %, A −2.9 %, B −9.6 %, C −2.3 %.
- Kaggle-year level (average forecast per day, groups 1–5, every calendar day 2018-08-01 – 2019-07-31; 2017/18 actual ≈ 1,001): card 1 1,059 (+5.7 %), card 3 887 (−11.4 %), A 950 (−5.2 %), B 833 (−16.8 %), C 967 (−3.4 %).
- B learns a CPI coefficient of −5.4 (CPI rose 92.6 → 95.5 while sales fell): the old trend under another name, so it pulls the Kaggle year further down. Card 7's Kaggle score is not explained by the price level.
- C's level correction per group: bread −4.0 %, rolls −8.4 %, croissants −7.9 %, confectionery −0.5 %, cakes −8.3 %, seasonal bread +5.3 %.
**Checks:** all passing (87 checks: 75 passed, 12 skipped because the Kaggle files are not on this laptop). New in `checks/test_level_fix.py` (16): default options give card 3 exactly; A has card 3's coefficients and training forecasts, trend constant after training; B uses the latest quarter with `available_from` ≤ planning day, never its own quarter, planning day = 1st of the previous month; C has no trend and its level comes from 2016-08-01 – 2017-07-31; shuffled validation sales leave all fits unchanged; all variants refuse validation rows; unknown trend option refused; prediction file (card 1's IDs, above 0, matches the shared code); recorded MAPE reproduces.
**Kaggle:** at the first run no files were written (no `data/kaggle/` on this laptop). Only A's file was written later, `data/kaggle/submission_card10_frozen_trend.csv` (see *Team choice* below); uploaded 2026-12-22: public score **0.21108** (card 3 0.23969, card 1 0.19990).
**Limits:** one validation year; the gap test is one more year, not independent, and was not part of the rule. The Kaggle-year level uses every calendar day, not the Kaggle IDs. C's level rests on one year. All variants still forecast too low on validation.
**Verdict:** forecast: **rejected** (all three) by the card's rule: best gain 0.23 points (C), at least 0.5 needed; card 3 stays as it is. Team question: should the gap test or the Kaggle-year level count for a level fix (a rule change after seeing the result, to be recorded as such), and should A or C be the input set for the network card? Finding: **accept** (`/review-results` 2026-12-22, see *Review* below).
**Backtest (added 2026-12-19, after the verdict; does not change it):** rolling origin, fit up to 2015-07-31 / 2016-07-31 / 2017-07-31, forecast every later year up to 2017/18 (notebook section 10). MAPE groups 1–5 (card 3 / A / C):
- training-only rows: 2015→2015/16: 20.55 / 21.13 / 22.24; 2015→2016/17: 20.27 / 21.88 / 23.07; 2016→2016/17: 17.21 / 17.44 / 17.45. Card 3 best in all 3 (average 19.34 / 20.15 / 20.92).
- rows with the validation year: 2015→2017/18: 19.47 / 21.53 / 22.69; 2016→2017/18: 18.23 / 17.76 / 17.93; 2017→2017/18: 17.19 / 17.01 / 16.97.
- Reading: the trend wins while sales are still falling (from the 2015 origin all forecast too high, A +9–10 %, C +11–12 %); A or C win only for the flat validation year with training to 2016 or later. A is better than C or within 0.04 points in every row. A level fix is a bet that sales stay flat; the backtest cannot tell whether they do in the Kaggle year. 6 overlapping rows, no error margin.
**Team choice (added 2026-12-19):** A becomes the linear model from now on (Thomas for the team, DECISIONS.md 2026-12-19), a choice on top of the rule, made after the result. Files: `3_Model/predictions/card10_frozen_trend_validation.csv` (format of cards 1–3); Kaggle `data/kaggle/submission_card10_frozen_trend.csv` (gitignored), written 2026-12-19 with the Kaggle files: 1,830 IDs in the order of `sample_submission.csv`; average forecast per opening day, groups 1–5: **946** (card 1 file 1,061, card 3 file 884; 2017/18 actual ≈ 1,001), i.e. A is 4.6 % – 9.5 % above card 3 per row. Not uploaded yet. Checks with all Kaggle files present: **90 passed, none skipped** (cards 1–4 Kaggle files recreated by rerunning their notebooks; their committed validation files are unchanged).
**Review (added 2026-12-22):** `/review-results` with two independent reviewers (validity, question). Both recommend **accept**; no blocking finding on validity.
- *Recomputed:* all four prediction files have card 1's 1,841 IDs; groups 1–5 MAPE A 17.01, B 17.45, C 16.97, card 3 17.19, card 1 21.03 and every per-group value reproduce; gap test reproduces. 79 checks passed, none skipped (temporary environment without TensorFlow, latest pandas).
- *Bootstrap over the 365 validation days (5,000 resamples, groups 1–5):* A − card 3 −0.18 points (95 % interval −0.32 to −0.03); C − card 3 −0.23 (−0.54 to +0.08); C − A −0.05 (−0.27 to +0.17); B − card 3 +0.25 (+0.15 to +0.35). The 0.5-point gain is never reached by A, by C in 4 % of resamples: the rejection is safe. A beats card 3 in 7 of 12 months.
- *Segments:* the gain is almost all bread (A −0.73, C −1.56 points); rolls slightly worse (A +0.25, C +0.35); confectionery unchanged; C much worse for seasonal bread (+6.8). Bias A −5.5 %: still too low.
- *Leakage:* none. B uses only CPI quarters with `available_from` ≤ planning day; C's level uses training residuals 2016-08-01 – 2017-07-31 only. The Kaggle-year level reads test dates, never labels.
- *Notes:* choosing A over C used the validation year after the result (gap test, 3 of 6 backtest rows); the public leaderboard has steered the choice (card 3's score started card 10), so later public scores of A and of the networks on A's inputs are no untouched test. The question-axis blocking findings (choice of A signed by one person; unclear whether card 1 or A is the team's forecast) are handled in DECISIONS.md 2026-12-22.
**Team choice confirmed (2026-12-22):** after A's Kaggle score (0.21108 vs card 3 0.23969) A stays the linear model (Thomas, DECISIONS.md 2026-12-22, for confirmation in the team call). **A also becomes the team's forecast**, replacing card 1 by the adoption rule (validation 17.01 % vs 21.03 %; DECISIONS.md 2026-12-22). On Kaggle card 1 is still better (0.19990 vs 0.21108); likely cause: Kaggle files fitted on the training years only, and A's frozen 2017 level is about 5 % too low for the test year.
**Commit:** the commit that adds this entry.

## 2026-12-15: Card 3 Kaggle score worse than card 1, diagnosis (Thomas)
**What looked wrong:** Kaggle public score card 3 **0.23969** (corrected 2026-12-19: first recorded as 0.24057, which is card 6's score) vs card 1 **0.19990** (both uploaded 2026-12-13), although card 3 was better on validation (groups 1–5: 17.19 % vs 21.03 %; all 6 groups, as Kaggle counts: 18.08 % vs 22.04 %).
**Ruled out:** broken or stale file (uploaded file = fresh card 3 fit, max difference 3e-11; IDs, order, units fine); different metric (Kaggle uses the same MAPE); seasonal bread (card 3 better there too); open-holiday flags (20 of 1,830 test rows, at most ~1 point).
**Tested, did not explain it alone:** one-year gap between training and evaluation, as in the Kaggle year. Card 3 still beats card 1 (groups 1–5): 18.23 vs 22.63 % (train to 2016-07, evaluate 2017-08 – 2018-07); 20.27 vs 25.71 % (train to 2015-07, evaluate 2016-08 – 2017-07).
**Most likely cause: level bias from card 2's trend, not the holiday flags.** The trend (−4.4 %/year) puts card 3's test-year forecast ~17 % below card 1 in every group and month: on an average opening day, groups 1–5, card 3 forecasts ≈ 884 vs ≈ 1,001 actually sold in 2017/18 (−11.7 %); card 1 forecasts ≈ 1,061 (+6 %). Sales per opening day had been flat: 995 / 980 / 1,001 (2015/16 – 2017/18), and seem to have risen in the test year. Simulation: validation-year sales × 1.12–1.15 and card 3 shifted one more trend year gives card 1 ≈ 19.1 %, card 3 ≈ 23.3–24.6 %, close to both Kaggle scores.
**Who is affected:** every model built on card 2 with its trend: cards 2, 3, 4 and the open cards 5, 6 (Prashant), 7 (Syed), 9 (Annika). Before a Kaggle upload, compare the file's average forecast per opening day (groups 1–5) with ≈ 1,001 (2017/18).
**Why validation missed it:** the validation year directly follows training and had a flat level, so a wrong trend cost little there.
**How to rerun** (shared code in `bakery/`, nothing else needed):
- Card 3 = `CalendarRegression(load_kiel_week(), open_holiday_by_group=True).fit(train)`; card 1 = `baseline.fit(train)`. MAPE per row = |actual − forecast| / actual, averaged.
- Test IDs: digits 1–6 = date (YYMMDD), digit 7 = product group.
- Gap test: fit both on 2013-07-01 – 2016-07-31 (or – 2015-07-31), predict the year starting 13 months later.
- Simulation: on the validation year, multiply actual `Umsatz` by k (0.95 – 1.20) and card 3's forecast by `exp(coef["trend_years"])` (= one more trend year); card 1 unchanged.
- Level per opening day: sum of `Umsatz` (groups 1–5) / number of distinct dates; years run August – July.
- Trend frozen (for the open question): clip `trend_years` of `model.design(rows)` at the end of training, then `exp(X @ model.coef)`; validation groups 1–5: 17.01 %.
**Limits:** the public score covers only part of the test year; the simulation assumes one even sales rise across all groups.
**Verdict:** Kaggle file of card 3 not better than card 1; card 1 stays the team's forecast (unchanged). Trend handling → team question (CANVAS, open questions). No permanent check added: a fixed limit would block legitimate models; raised as a team question instead.

## 2026-12-13: Card 4 Kiel Week, removal test (Thomas)
**Change vs. previous best:** card 2's calendar regression **without** Kiel Week × product group (5 inputs removed: `kiwo_g1` … `kiwo_g5`). Nothing else changes; no change to the shared code (the model gets an empty list of Kiel Week dates). Compared with card 2 (the card's base); card 1 stays the team's forecast.
**Data / features:** `umsatzdaten_gekuerzt.csv`, `kiwo.csv`. Training 2013-07-01 – 2017-07-31 (7,493 rows; 36 Kiel Week days), validation 1,841 rows (one Kiel Week, 2018-06-16 – 06-24: 9 days, 45 rows in groups 1–5). 104 inputs (card 2: 109). Notebook `3_Model/card4_kiel_week_removal.ipynb`, predictions `3_Model/predictions/card4_kiel_week_removal_validation.csv`.
**Config / seed(s):** none (deterministic, OLS). Design and decision rule chosen by Thomas before the run (DECISIONS.md, 2026-12-13).
**Validation result:** on the 9 Kiel Week days (groups 1–5): with Kiel Week (card 2) **19.62 %**, without (card 4) **24.40 %**, card 1 19.35 %. Groups 1–5 together: with 17.50 %, without 17.55 % (card 1: 21.03 %).
**By segment:**
- Kiel Week MAPE per group (with → without): bread 25.89 → 30.64, rolls 8.83 → 17.10, croissants 15.04 → 27.99, confectionery 22.94 → 19.23 (better without), cakes 25.41 → 27.06.
- Kiel Week effects in card 2 (training years, associations): croissants +26.8 %, rolls +22.4 %, confectionery +11.8 %, bread +10.0 %, cakes +8.3 %.
- Whole year: MAPE per group changes by at most 0.2 points and bias by less than 0.1 points (bias −3 % to −17 % per group, as card 2).
- Independent review: keeping Kiel Week is better on 8 of the 9 days; bootstrap over the days 3.1 to 6.3 points.
**Checks:** all passing (71 checks: 59 passed, 12 skipped because the Kaggle files are not on this laptop). New in `checks/test_kiel_week_removal.py` (11): 9 official Kiel Week days in the validation year; 45 validation rows of groups 1–5 in Kiel Week; the model has card 2's columns minus exactly the 5 Kiel Week columns; fit refuses validation rows; shuffled validation sales leave the coefficients unchanged; prediction file (card 1's 1,841 IDs, none missing, all above 0, matches the model); forecasts change most in Kiel Week; recorded MAPE per group reproduces; Kaggle file (template IDs and order, matches the training fit; skipped without the Kaggle files).
**Kaggle:** `data/kaggle/submission_card4_kiel_week_removal.csv` (1,830 IDs, gitignored). It has no Kiel Week effect in Kiel Week 2019 (45 test rows); if the team uploads a linear model, use one **with** Kiel Week.
**Limits:** one Kiel Week in the validation year (single case); the bootstrap measures day-to-day noise within that week, not year-to-year variation. Confectionery is worse with Kiel Week. Card 1 is as good as card 2 on these days partly for the wrong reason: card 2's trend starts too low, card 1 too high.
**Verdict:** forecast: **keep Kiel Week** by the card's rule (4.78 points better on the Kiel Week days, at least 0.5 needed; overall not worse). Card 2 stays as it is; card 1 stays the team's forecast. Finding: **accept** (Thomas, 2026-12-13; review found nothing blocking after the fixes).
**Commit:** the commit that adds this entry.

## 2026-12-13: Card 3 Open-holiday flag per product group (Thomas)
**Change vs. previous best:** card 2's calendar regression with the shared open-holiday flag replaced by one open-holiday flag per product group (`holiday_open_g1` … `_g5`, +4 inputs; seasonal bread has no row on an open holiday). Day before and day after stay shared. Nothing else changes. Compared with card 2 (the card's base); card 1 stays the team's forecast.
**Data / features:** `umsatzdaten_gekuerzt.csv`, `kiwo.csv`. Training 2013-07-01 – 2017-07-31 (7,493 rows; 17 open holidays), validation 1,841 rows (3 open holidays: 2017-10-03, 2018-04-02, 2018-05-10; 21 holiday-related days = 105 rows in groups 1–5). 113 inputs (card 2: 109). Code: option `open_holiday_by_group` in `bakery/calendar_regression.py` (off by default, card 2 unchanged); notebook `3_Model/card3_open_holiday_by_group.ipynb`, predictions `3_Model/predictions/card3_open_holiday_by_group_validation.csv`.
**Config / seed(s):** none (deterministic, OLS). Design and decision rule chosen by Thomas before the run (DECISIONS.md, 2026-12-13).
**Validation result:** holiday-related days (groups 1–5): **21.84 %** (card 2: 26.28 %, card 1: 27.52 %). Groups 1–5 together: **17.19 %** (card 2: 17.50 %, card 1: 21.03 %).
**By segment:**
- MAPE per group (card 2 → card 3): bread 20.71 → 19.26, rolls 11.69 → 11.63, croissants 18.07 → 17.94, confectionery 23.33 → 23.42 (worse), cakes 13.72 → 13.73; seasonal bread 46.43 → 46.43.
- Open-holiday effects (training years, associations): bread −45.2 %, rolls +64.6 %, croissants +66.9 %, confectionery +81.2 %, cakes +33.7 % (card 2: +29.5 % for all groups).
- The gain sits on the 3 open holidays (15 rows): MAPE 40.9 % → 11.9 %. Card 2 forecast 2 to 3.4 times the bread actually sold on these days. On the days before and after and on all other days the two cards differ by less than 0.5 points.
- Confectionery is too high on all 3 open holidays (+15 % to +28 %); holiday-related MAPE 33.99 → 35.22.
- Bias (card 3): bread −16.2 %, rolls −2.9 %, croissants −11.9 %, confectionery −12.2 %, cakes −6.2 %: card 2's trend is still in the model.
- Independent review: bootstrap over days, 95 % interval for the holiday-related MAPE difference −9.8 to −0.4 points.
**Checks:** all passing (71 checks: 59 passed, 12 skipped because the Kaggle files are not on this laptop). New in `checks/test_open_holiday_by_group.py` (14): with the option off the shared code gives card 2 exactly; the per-group flags add up to the shared flag; 4 more inputs than card 2; sample sizes (17 / 3 open holidays, 21 holiday-related validation days); fit refuses validation rows; shuffled validation sales leave the coefficients unchanged; prediction file (card 1's 1,841 IDs, none missing, all above 0, matches the model); forecasts change most on the open holidays; the gain sits on the open holidays (thresholds set after seeing the result: locks in the diagnosis, does not prove it); recorded MAPE per group reproduces; Kaggle file (template IDs and order, matches the training fit; skipped without the Kaggle files).
**Kaggle:** `data/kaggle/submission_card3_open_holiday_by_group.csv` (1,830 IDs, gitignored). The test year has 4 open holidays (20 rows).
**Kaggle (added 2026-12-15):** uploaded 2026-12-13, public score 0.23969 (corrected 2026-12-19: first recorded as 0.24057, which is card 6's score), worse than card 1, see diagnosis 2026-12-15.
**Limits:** the gain rests on 3 open holidays in one validation year; the per-group effects on 17 training days each. The review's interval (−9.8 to −0.4 points) does not rule out a gain below the 0.5-point minimum. Confectionery's effect looks too strong. Card 2's falling trend is unchanged, so every group is still forecast too low.
**Verdict:** forecast: **adopted** by the card's rule (4.44 points better on the holiday-related days, at least 0.5 needed; overall 17.19 % not higher than 17.50 %). This concerns the linear model only; card 1 stays the team's forecast (team call). Finding: **accept** (Thomas, 2026-12-13; both reviews: accept).
**Commit:** the commit that adds this entry.

## 2026-12-13: Card 7 Published inflation (Aqib)
**Change vs. previous best:** compared Annika's Card 2 calendar log-linear model with the same model plus the latest quarterly German inflation published before each planning day. Calendar inputs and the training-only fit were unchanged.
**Data / features:** `umsatzdaten_gekuerzt.csv`, `kiwo.csv`, and `data/external/inflation_germany_quarterly.csv`. For a target in month M+1, the planning day was the first day of month M; only inflation rows with `available_from` no later than that planning day were eligible. Training 2013-07-01–2017-07-31 (7,493 rows); validation 2017-08-01–2018-07-31 (1,841 rows).
**Config / seed(s):** ordinary least squares on log turnover; published inflation as one numeric input; deterministic.
**Validation result:** Card 1 seasonal baseline 21.030%; Annika's Card 2 calendar model 17.504%; Card 7 published-inflation model 17.566%. Gain versus Card 2: −0.062 percentage points.
**By segment:** versus Card 2, bread 19.621% vs 20.706% (−1.084 points), rolls 12.838% vs 11.693% (+1.146), croissants 18.202% vs 18.068% (+0.133), confectionery 23.035% vs 23.335% (−0.300), cakes 14.132% vs 13.717% (+0.416).
**Checks:** every training and validation row received an inflation value published no later than its planning day; the run has no missing inflation values and no prediction for closed days.
**Verdict:** DROP/INCONCLUSIVE. Card 7 worsened overall MAPE versus Card 2 rather than improving it by at least 0.5 points.
**Notebook:** `3_Model/published-inflation.ipynb`.

## 2026-12-13: Card 2 Calendar regression, formal run (team, Annika's version)
**Change vs. previous best:** model: seasonal baseline (card 1) → linear regression (OLS) on log(turnover). Same weekday × group and month × group pattern as card 1, plus one year trend, Schleswig-Holstein holiday flags (open, day before, day after) and Kiel Week × group. Design: Annika's choice, chosen by the team on 2026-12-13 (DECISIONS.md).
**Data / features:** `umsatzdaten_gekuerzt.csv`, `kiwo.csv`. Training 2013-07-01 – 2017-07-31 (7,493 rows), validation 2017-08-01 – 2018-07-31 (1,841 rows, same IDs as card 1). 109 inputs (each group's January is the reference month). Holidays from fixed dates + Easter, 36 in the training years. Code `bakery/calendar_regression.py`, notebook `3_Model/card2_calendar_regression.ipynb`, predictions `3_Model/predictions/card2_calendar_regression_validation.csv`.
**Config / seed(s):** none (deterministic, ordinary least squares).
**Validation result:** MAPE groups 1–5 together **17.50 %** (card 1: 21.03 %), 3.53 points better.
**By segment:**
- MAPE per group (card 1 → card 2): bread 19.91 → **20.71** (worse), rolls 18.87 → 11.69, croissants 21.03 → 18.07, confectionery 25.66 → 23.33, cakes 19.68 → 13.72; seasonal bread 54.31 → 46.43.
- Bias (card 1 → card 2): bread −3.8 → −16.5 %, rolls +10.6 → −2.9 %, croissants +1.6 → −11.9 %, confectionery +1.9 → −12.2 %, cakes +7.9 → −6.1 %. Bread is too low in all 12 validation months.
- Effects (training years, associations): trend −4.4 %/year; day before a holiday +31 %, open holiday +30 %, day after +19 %; Kiel Week croissants +27 %, rolls +22 %, bread +10 %; Sunday vs Monday rolls +51 %, bread −46 %.
- Diagnosis: turnover dropped once in 2015/16 and then stopped falling (bread 117 → 125, croissants 150 → 160 from the last training year to validation), while the one trend keeps falling. About 3 % of the gap comes from the log back-transform (smearing factor 1.028).
**Checks:** all passing (47). New in `checks/test_calendar_regression.py` (15), watched red first (5 failing because the output files did not exist): holiday list against official dates for 2016 and 2018; 36 holidays in training; Reformation Day only 2017 and from 2018; no Kaggle test row on 2018-10-31; day before/after by calendar day; one weekday and one month column per row; no sales or weather input; fit refuses validation rows; shuffled validation sales leave the coefficients unchanged; Sunday/Monday rolls effect against a hand computation; prediction file has card 1's 1,841 IDs, none missing, all above 0, matches the model; recorded MAPE per group reproduces; Kaggle file has the template's IDs and order and matches the training fit.
**Kaggle:** `data/kaggle/submission_card2_calendar_regression.csv` (1,830 IDs, gitignored). Average forecast per group 16–23 % below card 1's, because the trend is extended one more year; likely too low. Not uploaded.
**Limits:** one validation year; one trend estimate; the trend is the weak point of this design. No weather.
**Verdict:** forecast: **rejected** by the decision rule (bread worse; better in 4 of 5 groups and 3.53 points together). Card 1 stays the forecast (team, 2026-12-13, DECISIONS.md). Finding: open, `/review-results` not run yet; the team decides accept / redo (e.g. a different trend) / drop.
**Commit:** the commit that adds this entry.

## 2026-12-08: Card 1 (completed) Kaggle prediction file of the seasonal baseline (team)
**Change vs. previous best:** none to the model. Adds the last step of card 1: the Kaggle prediction file.
**Data / features:** the same baseline table as the card 1 run (training 2013-07-01 – 2017-07-31 only, product group × weekday × month). Test IDs from `data/kaggle/test.csv`: 1,830 IDs, 2018-08-01 – 2019-07-30, 355 days (confectionery 354, seasonal bread 56). Every test ID has a baseline value. Output: `data/kaggle/submission_seasonal_baseline.csv` (`id`, `Umsatz`), gitignored (competition rules, DECISIONS.md 2026-12-06).
**Config / seed(s):** none (deterministic). Hand recomputation in the check uses 20 IDs drawn with seed 2026.
**Validation result:** unchanged, MAPE groups 1–5 together 21.0 % (the recorded per-group MAPE checks stay green). No test score: the test year has no sales locally; the Kaggle score is the one-time test result.
**By segment:** average forecast per group in the test year: bread 120.9, rolls 408.7, croissants 162.8, confectionery 88.3, cakes 280.5, seasonal bread 69.7.
**Checks:** all passing (32). New in `checks/test_kaggle_submission.py`, watched red first (3 failing because the file did not exist yet): test IDs encode date + group and lie after the validation year; submission has the sample's columns and IDs in the same order; no missing values, all above 0; 20 forecasts recomputed by hand from training rows match. The checks are skipped with a message on laptops without the Kaggle files.
**Limits:** the table carries the validation bias (rolls +10.6 %, cakes +7.9 %) into the test year, and the test year starts a full year after training, so the Kaggle error is likely above 21.0 %. Kaggle's whole-year setting is not the monthly planning setting (CANVAS block 6; open questions).
**Review:** `/review-results`, two separate reviewers. Validity: nothing blocking (all 1,830 values recomputed independently; a train+validation table would fail the hand-recomputation check on all 20 IDs; skip works without the Kaggle files). Question: 1 blocking (limits missing) and 5 notes, all fixed in the text.
**Kaggle:** uploaded by the team on 2026-12-13 (Kaggle team formed). Public score **0.19990**. The public score covers only part of the test year, so it is not the same as the validation MAPE (21.0 %).
**Verdict:** forecast: reference (card 1 is the baseline, nothing to adopt or reject). Finding: **accepted** (Annika, 2026-12-13; review found nothing blocking after the fixes). Card 1 complete. Uploading to Kaggle is the team's step; agree who submits (5 submissions per day). When the score arrives, it is added to this log. Whether this baseline score counts as the project's test result or only as a reference on the leaderboard is a team question (CANVAS, open questions).
**Commit:** the commit that adds this entry.

## 2026-12-06: Card 1 Seasonal baseline, end to end (team)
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
**Not yet done:** the prediction file in the Kaggle format (done 2026-12-08, see the entry above).
**Verdict:** adopted as the reference. Finding: accepted (2026-12-13, see the entry above). The level bias for rolls and cakes is an open team question (CANVAS, open questions).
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
