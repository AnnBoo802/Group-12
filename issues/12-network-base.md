# Card 12: Base network for the tuning cards (course reference network) · Thomas

*Labels: `experiment`, `ready-for-agent` · Created 2026-12-19 by Thomas (agent draft) · Course week 7, option B (DECISIONS.md 2026-12-19: network tuning)*

## Hypothesis
The course's reference network is the common starting point for the four lever cards (inputs, learning rate / batch size / epochs, size, regularisation). This card does not try to win: it fixes a debugged base with a known validation MAPE and seed spread, so that each lever card changes **one** setting and is compared with it. Expected: about as good as card 11 (16.75 %), possibly a little worse because the network is smaller and the target is not on a log scale.

## Change
A new network, built from the course's specification; everything is fitted on the training years only (2013-07-01 – 2017-07-31).

- **Inputs:** card 10 A's 113 inputs, one-hot as in the linear cards (weekday × group, month × group, open-holiday flag per group, day before / after a holiday, Kiel Week × group, year trend frozen at the last training day), taken from the shared pipeline (`bakery/calendar_regression.py`, `trend="frozen"`). No scaling outside the model: the first layer normalises the inputs.
- **Network** (as planned; first layer replaced by a fixed Normalization layer, see *Change after the first debug attempt*): `BatchNormalization()` → `Dense(16, relu)` → `Dense(16, relu)` → `Dense(1)` (no activation). Loss MSE, optimizer Adam (Keras default learning rate 0.001), batch size 32 (Keras default).
- **Target:** sales in euros, standardised with the mean and standard deviation of the training rows; predictions scaled back to euros before the MAPE and the Kaggle file.
- **Training:** at most 300 epochs, early stopping on the validation loss with patience 20, best weights kept.
- **Seeds:** 0, 1, 2 (Python, NumPy, TensorFlow; deterministic operations).
- **Debug sequence** (`debug-training`): fixed seed, a batch of inputs next to its labels, starting loss ≈ 1, the number to beat (card 1), overfit one batch of 32 rows, then training and validation loss over the epochs and the regime.

**Folder:** `3_Model/card-12-network-base/` with the notebook, the card's own code (`network_base.py`) and its run log (`runs.csv`). The card imports only the shared pipeline in `bakery/` (data, split, metrics, card 10 A's input design), never another card's folder.

**Outputs:**
- `3_Model/card-12-network-base/card12_network_base.ipynb`, `network_base.py`, `runs.csv`
- validation predictions `3_Model/card-12-network-base/card12_validation.csv` (same 1,841 rows as card 1; one column per seed and their average)
- Kaggle file `data/kaggle/submission_card12_network_base.csv` (gitignored; average of the three seeds; uploaded only if the team decides)

**Compute budget:** 15 runs (DECISIONS.md 2026-12-19); planned: about 6 debug runs, 3 seeds, the rest spare. Every run is logged.

## Change after the first debug attempt (Thomas, 2026-12-19, before any final run)
**Attempt 1 (BatchNormalization, runs 1–6 of 15):** debug steps 1–5 passed, but step 6 showed the network far worse than card 1 (best validation MAPE 26.61 % at epoch 2, then rising to 32 %). Diagnosis (run 6, 20 epochs): the trained network's error on its own training rows is 0.11 in training mode but **0.84 in forecasting mode**. Cause: BatchNormalization normalises with the statistics of each batch of 32 rows; our inputs are sparse 0/1 columns (each 1 in at most 2.8 % of rows, 18 inputs in under 1 %), so the batch statistics differ strongly from the long-run statistics used for forecasting. Evidence: `3_Model/card-12-network-base/card12_attempt1_batchnorm.ipynb`, `runs_attempt1_batchnorm.csv`.

**Change (option a):** the first layer `BatchNormalization()` is replaced by a **`Normalization()` layer adapted once on the training rows** (fixed mean and standard deviation per input). It still normalises all inputs inside the model, as the course intends, but in the same way during training and forecasting. Everything else stays: 16 → 16 → 1, ReLU, MSE, Adam, batch size 32, ≤ 300 epochs, patience 20, standardised sales in euros, seeds 0, 1, 2, and the decision rule below. The debug steps are redone with the new layer (runs 7 onwards). This change was made **after** seeing the debug result; the decision rule is unchanged.

**First try with the fixed Normalization (runs 7–8):** stopped at step 3: starting loss 3.23 with seed 0 (1.33 / 1.30 with seeds 1 / 2) against a threshold of 2. Cause understood: the fixed normalisation turns a rare 0/1 input's 1 into a large value (up to 25), so the untrained network's first guesses swing more. Kept the network (Thomas, 2026-12-19); step 3 passes "within a small factor of 1" (below 5). Runs 7–8 trained but were not logged before the stop; they are recorded in `runs_interrupted_7_8.csv` and count. Budget after the redo: 12 of 15, 3 for the final seeds.

## Decision rule
*Confirmed by Thomas on 2026-12-19, before the first run.* Compared with **card 10 A** (best model, validation groups 1–5: 17.01 %), on the same 1,841 validation rows as card 1, overall and per product group, as the course asks:

- **Better than card 10 A** only if the average validation MAPE of seeds 0, 1, 2 (groups 1–5 together) is **at least 0.5 points lower** (16.51 % or lower) **and** the difference is larger than the spread between the seeds (highest − lowest).
- Per product group: report the average of the seeds next to card 1, card 10 A and card 11; a group counts as better only where the difference is larger than that group's seed spread.
- **Whatever the verdict**, card 12 becomes the **base for the lever cards** (decided in advance, DECISIONS.md 2026-12-19): its average MAPE and seed spread are the numbers each lever card has to beat.

Two verdicts go into the log entry: **forecast** adopted / rejected (by this rule) and **finding** accept / redo / drop (from `/review-results`).

**Limit:** early stopping chooses the epoch on the validation year, so the validation MAPE is slightly optimistic (card 11: about 0.1 points).

## Run: 2026-12-19
**Notebook:** `3_Model/card-12-network-base/card12_network_base.ipynb` · **Run log:** `runs.csv` (15 of 15 runs: attempt 1 runs 1–6, interrupted 7–8, debug 9–12, final 13–15) · **Validation:** 2017-08-01 – 2018-07-31, 1,841 rows.
**Debug (fixed Normalization):** all steps passed; regime **mild overfitting** (300 epochs without early stopping: validation loss lowest at epoch 17, 0.114 → 0.125 at epoch 300, while training loss falls 0.121 → 0.103). Final seeds stopped at their best epochs 17, 30, 9.

**Validation MAPE % per product group:**

| Product group | Card 1 | Card 10 A | Card 11 | Seed 0 | Seed 1 | Seed 2 | **Card 12 (average of seeds)** | Seed spread |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 Bread | 19.91 | 18.53 | 18.33 | 19.69 | 20.81 | 21.68 | **20.73** | 1.98 |
| 2 Rolls | 18.87 | 11.89 | 11.25 | 11.15 | 11.10 | 12.17 | **11.47** | 1.07 |
| 3 Croissants | 21.03 | 17.51 | 17.44 | 18.64 | 18.98 | 19.40 | **19.01** | 0.76 |
| 4 Confectionery | 25.66 | 23.53 | 22.40 | 25.21 | 25.03 | 23.67 | **24.64** | 1.55 |
| 5 Cakes | 19.68 | 13.62 | 14.33 | 15.58 | 14.62 | 15.14 | **15.11** | 0.97 |
| **Groups 1–5 together** | **21.03** | **17.01** | **16.75** | 18.06 | 18.11 | 18.41 | **18.19** | 0.36 |
| 6 Seasonal bread (separate) | 54.31 | 46.68 | 53.80 | 59.64 | 57.67 | 60.01 | **59.11** | 2.34 |

**Verdict:** forecast **not better than card 10 A** by the rule: 18.19 % (1.18 points worse); no product group better by more than its seed spread. Card 10 A stays the best model. As decided in advance, card 12 is the **base for the lever cards: 18.19 %, seed spread 0.36 points**. Not part of the rule: the averaged forecast of the three seeds gives 17.11 %.

**Known limit (Thomas, 2026-12-19, option A: kept as it is):** the network forecasts sales in euros as a sum of effects, so it can forecast **below 0 €**: one validation row (seasonal bread, 2017-10-30, actual 64.6 €, forecast −46.6 € on average; all three seeds below 0) and one Kaggle row (bread, 2018-10-03, German Unity Day, −12.3 €). Effect on the MAPE: none for groups 1–5 (the decision measure; the row is seasonal bread), about 1.3 points for seasonal bread alone, about 0.04 points over all rows. Not clipped, so the base stays exactly as debugged. Suggestion for the **inputs lever** (lever 1): a log target as one option, which cannot go below 0 (card 11 uses it).

**Other limits:** the stopping epoch is chosen on the validation year, so 18.19 % is slightly optimistic (lowest possible MAPE per seed 0.04–0.27 points lower). One validation year. The three seeds show the spread from the random start only, not the uncertainty from the data (bootstrap over validation days: card 12 minus card 10 A +1.18 points, 95 % interval +0.68 to +1.66).

## Checks
- **Stay green:** all earlier checks.
- **New** (`checks/test_network_base.py`, all passing):
  - the card's code imports nothing from another card's folder
  - inputs are card 10 A's design (unscaled; the model normalises them); target scaling uses training rows only; validation turnover does not change the inputs; round trip back to euros
  - the model has the layers Normalization (fixed, adapted on the training rows), 16, 16, 1; same seed → same start weights (with TensorFlow)
  - run log: runs 1–15, within the budget of 15; the final runs follow the stopping rule (batch 32, patience 20, at most 300 epochs, stop = best epoch + 20 or 300)
  - prediction file: card 1's 1,841 IDs, none missing, average column = mean of the seeds; recorded MAPE per seed reproduces (18.06 / 18.11 / 18.41)
  - known limit pinned: only ID 1710306 is at or below 0 on validation; Kaggle file has template IDs and order and at most one value ≤ 0 (skipped without the Kaggle files)

## Blocked by
Card 10 A (best linear model, done 2026-12-19). Lever cards are blocked by this card.
