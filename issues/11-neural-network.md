# Card 11: Neural network on card 10 A's inputs · Thomas

*Labels: `experiment`, `ready-for-agent` · Created 2026-12-19 by Thomas (agent draft) · Week 7 task: network card with the debug-training sequence and three seeds*

## Hypothesis
Card 10 A (card 3 with the trend frozen at the end of training) is a linear model on log(turnover): every input adds a fixed percentage, independent of the others. A small neural network on the **same 113 inputs** can learn combinations the linear model cannot (e.g. a holiday effect that differs by month, or a weekday pattern that changes with the season). If such combinations matter, the network's validation MAPE should be lower.

## Change
Model only. The inputs are exactly card 10 A's design matrix (`CalendarRegression(kiel_week, open_holiday_by_group=True, trend="frozen")`, 113 columns: weekday × group, month × group, open-holiday flag per group, day before / after a holiday, Kiel Week × group, year trend frozen at the last training day). Fitted on the training years only (2013-07-01 – 2017-07-31).

- **Preprocessing** (`bakery/network.py`): the trend column is standardised with the training mean and standard deviation; the 0/1 columns stay 0/1. Target: log(turnover), standardised with the training mean and standard deviation. Forecast = exp(scaled-back output), always above 0.
- **Network (debug version):** dense layers 64 → 32 → 1, ReLU, Adam, mean squared error on the standardised log target. No dropout, no batch normalisation, no weight decay until the debug sequence has passed step 8.
- **Seeds:** **0, 1, 2** (Thomas, 2026-12-19), set for Python, NumPy and TensorFlow, with deterministic operations.
- **Debug sequence** (`debug-training` skill, course week 7): (1) same seed twice → same loss curve; (2) inspect a batch; (3) initial loss ≈ 1; (4) trivial baseline; (5) overfit one small batch; (6) full training without regularisation; (7) learning-rate sweep; (8) training vs. validation curves, name the regime. Then the final version with the three seeds.

**Outputs:**
- notebook `3_Model/card11_neural_network.ipynb`
- run log `experiments/card11_runs.csv` (date, configuration, seed, loss per epoch, validation MAPE)
- validation predictions `3_Model/predictions/card11_neural_network_validation.csv` (same 1,841 rows as cards 1–10, one column per seed and their mean)
- Kaggle file `data/kaggle/submission_card11_neural_network.csv` (gitignored; fitted on the training years only). Not uploaded until the team decides.

## Final version (fixed after the debug sequence, before the three-seed run; Thomas, 2026-12-19)
Debug result: all 8 steps passed; regime **overfitting** (step 8, learning rate 0.0003: validation loss lowest at epoch 31, then rising while the training loss keeps falling).
- learning rate **0.0003**
- **early stopping** on the validation loss: stop when it has not improved for **10 epochs**, then go back to the weights of the best epoch; at most **200 epochs**
- otherwise the network of steps 6–8 unchanged (64 → 32 → 1, ReLU, Adam, batch size 64, no dropout)
- seeds 0, 1, 2; the verdict uses the **average of the three seeds' MAPE**. The Kaggle file uses the average of the three seeds' forecasts.

## Decision rule
Compared with **card 10 A** (best linear card, validation groups 1–5: **17.01 %**) and card 1 (21.03 %), on the same 1,841 validation rows (Thomas, 2026-12-19):

- **Adopt** if the **average** validation MAPE (groups 1–5 together) of the three seeds is **16.51 % or lower** (at least 0.5 points below card 10 A).
- **Inconclusive** if the average is 16.51 % or lower but the spread between the three seeds (highest − lowest) is larger than the gain over card 10 A: the gain could come from the random start.
- **Reject** otherwise; card 10 A stays the best model.

**Report next to it:** MAPE, MAE and bias per product group for each seed and the average; card 1 and card 10 A; the loss curves and the named regime (underfitting / overfitting / good fit).

**Limit:** the number of training epochs is chosen on the validation year (step 8), so the verdict uses the same year that set the epochs: the validation MAPE is slightly optimistic. The Kaggle year is the independent test.

Two verdicts go into the log entry: **forecast** adopted / rejected / inconclusive (by this rule) and **finding** accept / redo / drop (from `/review-results`).

**Compute budget for tuning (step 9):** not set yet; *team decides* before any tuning card.

## Checks
- **Stay green:** all earlier checks.
- **New** (`checks/test_neural_network.py`):
  - the network's inputs are exactly card 10 A's design matrix (same columns, same values before scaling)
  - scaling statistics come from the training rows only (changing validation rows does not change them)
  - target scaling round trip: scaling and scaling back gives the turnover again; forecasts above 0
  - same seed → same weights and same loss curve (step 1); different seeds → different starting weights
  - prediction file: card 1's 1,841 IDs, none missing, all above 0; the recorded MAPE reproduces
  - Kaggle file: template IDs and order (skipped without the Kaggle files)

## Blocked by
Card 10 (done 2026-12-19).

## Run: 2026-12-19
**Notebook:** `3_Model/card11_neural_network.ipynb` · **Run log:** `experiments/card11_runs.csv` · **Validation:** 2017-08-01 – 2018-07-31, 1,841 rows.
**Debug sequence:** all 8 steps passed; regime **overfitting** without a stopping rule (validation loss lowest at epoch 31, then rising). Final seeds stopped at their best epochs 31, 36, 32.

**Validation MAPE % per product group:**

| Product group | Card 1 | Card 10 A | Seed 0 | Seed 1 | Seed 2 | **Network (average of 3 seeds)** |
|---|---:|---:|---:|---:|---:|---:|
| 1 Bread | 19.91 | 18.53 | 18.51 | 18.16 | 18.32 | **18.33** |
| 2 Rolls | 18.87 | 11.89 | 11.47 | 10.74 | 11.54 | **11.25** |
| 3 Croissants | 21.03 | 17.51 | 17.40 | 17.46 | 17.46 | **17.44** |
| 4 Confectionery | 25.66 | 23.53 | 22.09 | 22.38 | 22.74 | **22.40** |
| 5 Cakes | 19.68 | 13.62 | 14.19 | 14.11 | 14.71 | **14.33** |
| **Groups 1–5 together** | **21.03** | **17.01** | 16.73 | 16.57 | 16.95 | **16.75** |
| 6 Seasonal bread (separate) | 54.31 | 46.68 | 53.47 | 50.43 | 57.50 | **53.80** |

**Verdict:** forecast **rejected** by the rule: 16.75 % > 16.51 %; gain over card 10 A 0.26 points, smaller than the seed spread (0.39). Card 10 A stays the best model. Bootstrap over validation days (independent review): difference −0.26 points, 95 % interval −0.68 to +0.15. Not part of the rule: the averaged forecast of the three seeds gives 16.44 %. Finding: see `experiments/LOG.md`.
