
# Decisions

Newest first. One entry per decision taken at a stop point.

<!--
## YYYY-MM-DD: <short title>
**Canvas block:** <number>
**Decision:** <what was decided>
**Reason:** <why>
**Alternatives considered:** <what else, and why not>
**Decided by:** <names>
-->

## 2026-12-22: Week 4 merge conflict on purpose: what we did and how it was resolved
**Canvas block:** none (team workflow, course week 4)
**Course task:** make a conflict on purpose: two people change the same line of block 2 in `CANVAS.md`, both commit, both sync; the second one gets a conflict, resolves it in the merge editor, then commits and syncs.
**What we did:**
- *Test on purpose (week 4 session):* two members edited the same Markdown file at the same time and got the conflict locally. The second person did not resolve it in the merge editor but deleted their own change before pushing, so the test left no trace on GitHub. It was not documented at the time.
- *Real conflicts afterwards, resolved and pushed:*
  - **2026-11-22, Prashant, merge `05e8ce5`** (his data exploration `10b92c2` against the team setup on `main`): conflict in `CANVAS.md`, block 5 (Data) and block 8 (Checks), and in `docs/data-fact-sheet.md`, which both sides had created. Resolved in the merge commit by combining both sides, mostly keeping the version from `main`; duplicate glossary entries from the same merge were consolidated in the next commit (`518685e`, "Consolidate glossary entries after merge").
  - **2026-12-14, Annika, merge `2594a94`** (`main` with cards 3, 4, 7 and the Kaggle rules into the branch `card9-year-ago`): conflicts in `DECISIONS.md`, `experiments/LOG.md` and `bakery/calendar_regression.py`. Resolved in the merge commit by keeping both sides: the new entries from `main` and card 9's, and both code changes.
- *Why the conflicts happen:* `DECISIONS.md` and `experiments/LOG.md` are written newest first, so two branches that each add an entry at the top always collide there.
**Lesson:** pull before starting work; one branch per card; when two entries collide at the top of a file, keep both, newest first; resolve the conflict instead of deleting one side.
**Decision:** recorded as the team's week 4 conflict exercise: the test on purpose, and the two real conflicts above as the conflicts resolved in the merge editor and pushed.
**Decided by:** Thomas (2026-12-22)

## 2026-12-22: Card 10 A becomes the team's forecast, replacing card 1
**Canvas block:** 4, 9, 11
**Decision:** card 10 A (card 3 with the trend frozen at the last training day) is the **team's forecast** from now on. It replaces card 1 (seasonal baseline), which stays the reference every card is compared with. The README section "For the operations manager" and canvas block 11 must state the Kaggle gap and its likely cause honestly (below).
**Reason:** the adoption rule (2026-12-13, "Overall MAPE decides whether a card is adopted"): a change is adopted if the validation MAPE for groups 1–5 together is at least 0.5 points lower than the current forecast. A: **17.01 %** vs card 1 **21.03 %**, 4.0 points lower. A is also better in every product group: bread 18.53 vs 19.91, rolls 11.89 vs 18.87, croissants 17.51 vs 21.03, confectionery 23.53 vs 25.66, cakes 13.62 vs 19.68, seasonal bread 46.68 vs 54.31. The split decision (2026-11-17) chooses on the validation year; the Kaggle year is the test, so its public score does not decide.
**Why this comes only now:** card 2 was rejected against card 1 under the old "every group" rule (2026-12-13); cards 3 and 10 were judged against the best linear card, not against card 1. The best linear model had not yet been compared with card 1 under the overall rule.
**The Kaggle gap (to be stated in the memo):** on the public leaderboard card 1 is still better (0.19990) than A (0.21108). Likely cause: the Kaggle files are fitted on the training years only (to 2017-07-31), so the test year starts a year after training ends. A keeps the level of 2017 and forecasts about 5 % below 2017/18 (946 vs ≈ 1,001 per opening day, groups 1–5), while sales seem to have risen in the test year (LOG 2026-12-15). Card 1 averages all training years, including the higher early years, so its level comes out higher (1,061) by chance, which suits a rising year. In the manager's monthly planning with recent sales, this one-year gap does not occur; the validation year is the closer simulation of that.
**Limits:** one validation year; the public score covers part of the test year only; whether sales keep rising is unknown, and A's level would then stay too low. Not tested: refitting A on training plus validation for the Kaggle file (would show whether the gap closes; needs its own card with a rule written before the run).
**Alternatives considered:** card 1 stays the forecast because of its public Kaggle score (would choose on the test year, against the split decision of 2026-11-17, and ignore a 4-point validation gain); first test a refit on training plus validation (possible later card, see Limits).
**Decided by:** Thomas (2026-12-22); to be confirmed by the team in the team call

## 2026-12-22: Card 10 finding accepted; A confirmed as the linear model after its Kaggle score
**Canvas block:** 9, 10
**Decision:**
- **Finding verdict for card 10: accept** (`/review-results`, two independent reviewers, one per axis, 2026-12-22; both recommended accept).
- **Forecast verdict unchanged: rejected** (all three variants) by the card's rule written before the run: best gain 0.23 points (C), at least 0.5 needed. It stays in the log as it is.
- **A (card 3 with the trend frozen at the last training day) is confirmed as the linear model** from now on, the reference for all later cards and the inputs of the network cards (11, 12 and the lever cards). This confirms the choice of 2026-12-19 ("Card 3's trend is frozen at the end of training"), now with a Kaggle score as evidence. It is the purpose card 10 was built for: improving card 3, whose falling trend pulled the Kaggle year too low (LOG 2026-12-15).
**Reason:**
- **Kaggle public score of A: 0.21108** (uploaded 2026-12-22), against card 3 0.23969: almost 3 points better, as the level-bias diagnosis of 2026-12-15 expected. Best Kaggle score of all models so far (card 7 0.21390, card 12 0.21768, card 11 0.22017); card 1 (0.19990) is still better.
- Validation (groups 1–5): A 17.01 % vs card 3 17.19 %. Bootstrap over the 365 validation days (5,000 resamples): A − card 3 −0.18 points, 95 % interval −0.32 to −0.03 (real, but below the 0.5-point minimum gain).
- A changes no fitted coefficient of card 3, only how the trend continues after training.
**Review results (2026-12-22):**
- *Validity: accept, no blocking finding.* Every reported number reproduces from the committed prediction files (same 1,841 validation rows as card 1; A 17.01, B 17.45, C 16.97, card 3 17.19, card 1 21.03; per group; gap test). 79 checks passed, none skipped (temporary environment without TensorFlow, latest pandas, not the `uv.lock` versions). No leakage: B uses only CPI quarters published by the planning day; C's level comes from training rows only (shuffling validation sales leaves it unchanged). Notes: (1) the gain hides losers: almost all of it is bread (A −0.73 points), rolls are slightly worse (A +0.25, C +0.35), C makes seasonal bread worse (+6.8 points); all variants still forecast too low (bias A −5.5 %); (2) C − A −0.05 points (−0.27 to +0.17): A and C cannot be told apart on validation; B is reliably worse (+0.25 points vs card 3); (3) the gap test and half of the backtest rows reuse the validation year, so choosing A over C is a choice on validation after the result (small effect); (4) two checks are weak: the prediction file is checked against the same code, and C's offsets are not recomputed independently.
- *Question: accept after two fixes.* Card 10 answers a real question (the 2026-12-15 Kaggle diagnosis): freezing the trend removes most of the level bias, the published CPI does not. The rule was applied as written; the choice of A was openly a choice on top of it. Blocking findings: (1) the choice of A was signed "Thomas, for the team" without a team call → this entry, for confirmation in the team call; (2) it is unclear whether card 1 or A is the team's forecast → **still open**, see below. Notes: the reasons for A were selective (the backtest's training-only rows favour card 3's trend); missing limit added below; outdated text fixed (notebook cell 0: card 3's Kaggle score 0.23969, not 0.24057; LOG "Kaggle:" line; canvas "Finding: open").
**Limits:**
- A is a bet that sales stay flat after training. While sales were still falling (backtest from 2015), card 3's trend was better.
- The public leaderboard has now been used to choose between cards (card 3's score started card 10; A's score confirms it), so A's public score, and those of the networks built on A's inputs, are no longer an untouched test. The private leaderboard at the end is the clean estimate.
- Sales seem to have risen in the Kaggle year (LOG 2026-12-15), and A still forecasts about 5 % below the 2017/18 level (946 vs ≈ 1,001 per opening day, groups 1–5), so A probably still forecasts too low there.
**Team's forecast:** decided in the entry above (2026-12-22): A replaces card 1 as the team's forecast, by the adoption rule.
**Alternatives considered:** keep card 3 (follows the rule literally, but worse on validation and almost 3 points worse on Kaggle; the networks would need new inputs); C recent level (as good as A on validation, worse for seasonal bread, overshoots while sales fall).
**Decided by:** Thomas (2026-12-22); to be confirmed by the team in the team call

## 2026-12-19: Card 12 base network: fixed Normalization layer instead of BatchNormalization
**Canvas block:** 9
**Decision:** the base network's first layer is a `Normalization()` layer adapted once on the training rows (fixed mean and standard deviation per input) instead of the course's `BatchNormalization()`. All other settings of the course's reference network stay. The lever cards start from this network.
**Reason:** debug attempt 1 (runs 1–6 of 15): with BatchNormalization the trained network's error on its own training rows was 0.11 in training mode but 0.84 in forecasting mode, and its validation MAPE was 26.6 % or worse (card 1: 21.03 %). Our inputs are sparse 0/1 columns, so the statistics of a batch of 32 rows differ strongly from the long-run statistics used for forecasting. A fixed normalisation normalises the inputs the same way in training and forecasting.
**Note:** decided after seeing the debug result; the card's decision rule is unchanged. Attempt 1 is kept as evidence (`3_Model/card-12-network-base/card12_attempt1_batchnorm.ipynb`, `runs_attempt1_batchnorm.csv`); its 6 runs count against the card's budget of 15.
**Alternatives considered:** BatchNormalization with larger batches (only reduces the problem; batch size is lever 2); keep BatchNormalization (base worse than card 1, unusable for the lever cards).
**Decided by:** Thomas (2026-12-19)

## 2026-12-19: Debug step 3 (starting loss): "small factor" defined as below 5
**Canvas block:** 9
**Decision:** for our network cards (card 12 and the lever cards built on it; mean squared error on a standardised target), debug step 3 passes if the starting loss of the untrained network is **between 0.5 and 5** for every seed. Expected value: about 1.
**Where the course leaves it open:** the course's debug-training guide says "for mean squared error on standardised targets about 1 [...] *Pass:* within a small factor of the expected value", without a number.
**How the limit came about:**
1. *Expected value:* the untrained network forecasts roughly 0, and the standardised target has mean 0 and standard deviation 1, so the starting loss is about 1 (on card 12's 7,493 training rows: exactly 1.0 for a forecast of 0).
2. *What step 3 should catch:* a target that was not scaled at all. Computed on card 12's training rows (mean 209.3 €, standard deviation 147.8 €): sales in euros not standardised → starting loss about **65,656**; log sales not standardised → about **26.6**. Both are far above 5.
3. *What our network legitimately produces:* the fixed Normalization layer turns a rare 0/1 input's 1 into a large value (up to 25), so the untrained network's first guesses swing more. Starting losses: seed 0 **3.23**, seed 1 1.33, seed 2 1.30.
4. *Choice:* 5 is about five times the expected value, still "a small factor", leaves room for the swing in point 3, and is far below the errors in point 2. The lower bound 0.5 catches a loss that is suspiciously small before training (e.g. the target leaking into the inputs).
**Honest note:** the first limit (below 2, chosen by the agent when writing the notebook) was raised to 5 **after** seed 0 failed it (runs 7–8), and before any final run; the decision rule for the verdict is not affected. The limit does **not** catch every scaling error: a target divided by its standard deviation without subtracting the mean would start at about 3.0, inside the limit. That error is covered by debug step 2 (a batch next to its labels) and by the check on the target scaling in `checks/test_network_base.py`, not by step 3.
**Alternatives considered:** below 2 (fails our network for an understood, harmless reason); below 10 (still far below the errors in point 2, but further from "small"); no number (not checkable).
**Decided by:** Thomas (2026-12-19)

## 2026-12-19: Card 12 finding accepted
**Canvas block:** 9
**Decision:** card 12's finding is **accepted**: the base network (fixed Normalization, 2 × 16 ReLU, euros target, card 10 A's inputs) gives 18.19 % on validation groups 1–5 (seeds 18.06 / 18.11 / 18.41, spread 0.36), not better than card 10 A (17.01 %). Card 10 A stays the best model; card 12 is the base for the lever cards.
**Reason:** `/review-results` with two independent reviewers: no blocking finding on validity, every number reproduces; the one blocking finding on the question axis (a sentence in the notebook about where the debugging changes are recorded) is fixed. Both recommended accept.
**Still open for the team:** confirm the fixed Normalization base before the first lever card runs; decide when a lever card counts as better than the base (0.5-point minimum gain, or more than the seed spread; whether to report the bootstrap interval next to it).
**Decided by:** Thomas (2026-12-19)

## 2026-12-19: Network tuning: base card, levers per member, compute budget
**Canvas block:** 9
**Decision:**
- **Base card first (option B):** before any tuning card, card 12 trains the course's reference network (BatchNormalization first — replaced by a fixed Normalization layer, see the entry above —, 2 × 16 neurons ReLU, one linear output, MSE, Adam, batch size 32, at most 300 epochs, early stopping on the validation loss with patience 20 and the best weights kept, sales standardised with the training mean and standard deviation) on card 10 A's inputs, with seeds 0, 1, 2. All lever cards change **one setting** from this base and compare with it. Built by **Thomas**.
- **Levers, one per member** (course week 7, most important first):
  1. inputs (which features, how they are normalised): *Prashant or Annika, to be decided*
  2. learning rate, batch size and epochs: **Thomas**
  3. size (layers, neurons): **Aqib**
  4. regularisation (dropout, L2, early stopping; start with Dropout(0.2) or L2 0.001): *Prashant or Annika, to be decided*
- **Compute budget:** **15 runs per member** for the lever cards. A run is one training from start to stop; debug runs and seed repeats count, failed runs too. The base card has its own budget of 15 runs (not counted against Thomas's lever card). Every run is logged in the card's run log; stop when the budget is spent and report the best result within it.
- **Search:** one setting at a time, a few values fixed on the card before the first run (e.g. learning rate in steps of ten: 0.01, 0.001, 0.0001), each value with seeds 0, 1, 2. The base card's three seeds count as each lever's current value.
- **Folders:** each network card gets its own folder in `3_Model/` (e.g. `3_Model/card-12-network-base/`) with its notebook, its own code and its run log; a card never imports code from another card's folder (shared pipeline code in `bakery/` is allowed). Kaggle files stay in `data/kaggle/` (gitignored, DECISIONS.md 2026-12-06).
**Reason:** course week 7 (network card, levers, budget); option B so that every lever card starts from the same known network.
**Alternatives considered:** card 11 as the base (option A): already debugged, but not the course's reference network (64/32, no BatchNormalization, log target).
**Decided by:** Thomas, with the team's lever choices of Aqib and Thomas (2026-12-19); Prashant and Annika still choose between inputs and regularisation.

## 2026-12-19: Card 11 neural network: forecast rejected, finding accepted; card 10 A stays the best model
**Canvas block:** 9, 10
**Decision:** the neural network of card 11 (dense 64 → 32 → 1 on card 10 A's 113 inputs; seeds 0, 1, 2; learning rate 0.0003; early stopping with patience 10, at most 200 epochs) is **not adopted**: the average validation MAPE of the three seeds (groups 1–5) is 16.75 %, above the threshold of 16.51 % fixed before the run. Card 10 A (17.01 %) stays the best model. The finding is **accepted**. The Kaggle file of the network is written locally and **not uploaded**. *(Correction 2026-12-22: it was uploaded on 2026-12-19, public score 0.22017; see experiments/LOG.md, Kaggle table and Card 11 entry.)*
**Reason:** rule applied as written. Both `/review-results` reviewers found no blocking issue; the gain over card 10 A (0.26 points) is smaller than the spread between seeds (0.39) and within the bootstrap interval (−0.68 to +0.15).
**Note:** the averaged forecast of the three seeds (16.44 %) would pass the threshold but was not the rule fixed before the run; it does not change this verdict. Using averaged forecasts in a later card must be written into that card before its run.
**Alternatives considered:** inconclusive (applies only when the average passes the threshold); redo with averaged forecasts (would move the goalposts after the result).
**Decided by:** Thomas (2026-12-19)

## 2026-12-19: Card 3's trend is frozen at the end of training (card 10, variant A)
**Canvas block:** 9
**Decision:** from now on the linear model is card 3 with its year trend **frozen at the last training day** (card 10 variant A, `CalendarRegression(..., open_holiday_by_group=True, trend="frozen")`). It is the best linear card for later comparisons, including the network card. Validation file: `3_Model/predictions/card10_frozen_trend_validation.csv`; Kaggle file `data/kaggle/submission_card10_frozen_trend.csv` (written where the Kaggle files are), **not uploaded yet**.
**Reason:** card 3's trend (−4.4 %/year) keeps lowering the forecast after training, although sales were flat from 2015/16 on (Kaggle: card 3 0.23969 vs card 1 0.19990, LOG 2026-12-15). A lifts the Kaggle-year level from −11 % to −5 % vs 2017/18 and is better a year ahead (gap test 17.76 % vs 18.23 %). In the backtest A is better than C or within 0.04 points in every row.
**Note:** decided **after** seeing the results. By card 10's own rule A is **rejected** (0.18 points better on validation, 0.5 needed); that verdict stands in the log. This decision is a team choice on top of the rule, a bet that sales stay flat: in the backtest the falling trend won in the training years while sales were still falling.
**Alternatives considered:** C recent level (overshoots more while the level falls); B price level (pulls the forecast further down); keep card 3's trend (best in the backtest's training-only rows, worst level for the Kaggle year).
**Decided by:** Thomas, for the team (2026-12-19)

## 2026-12-15: No end-of-month card: the training years show no drop at the end of the month
**Canvas block:** 2, 9
**Decision:** no experiment card for an end-of-month input. Only the finding is recorded.
**Finding (exploration, training years 2013-07-01 – 2017-07-31 only; validation year not used):**
- Method: each day compared with the usual turnover for its product group × weekday × month (card 1's table), so weekdays and seasons do not fake an effect. Holiday-related days (open, day before, day after) and 20 Dec – 2 Jan left out; 6,938 of 7,493 rows used.
- Last 5 days of the month minus all other days, in points: bread +1.8, rolls +1.6, croissants +1.0, confectionery −0.7, cakes −0.7. Every 95 % interval of the last-5-days average overlaps the rest; no group 1–5 shows a drop of even 2 %.
- Seasonal bread: +35 points in the last 5 days, but this is the season changing within the month (end of November +48 %, start of Advent; end of December −43 %), not an end-of-month effect.
**Reason:** an input with no visible effect on the training years is very unlikely to reach the rule of at least 0.5 MAPE points better overall (DECISIONS.md, 2026-12-13). The finding itself answers the question for the operations manager: no end-of-month adjustment is needed.
**Limits:** association on four training years only; the exploration script and chart are not in the repository.
**Alternatives considered:** card 10 = card 2 + a "last 5 days of the month" flag per group, on its own branch (not chosen: no effect to exploit).
**Decided by:** Annika (2026-12-15)

## 2026-12-13: Cards 3 and 4 (Thomas): open-holiday flag per group, Kiel Week removal test
**Canvas block:** 9
**Decision (chosen before the runs):**
- **Card 3** becomes an addition to card 2: the shared open-holiday flag `holiday_open` is replaced by one open-holiday flag per product group (+4 inputs). The flags for the day before and the day after a holiday stay shared, as in card 2.
- **Card 4** becomes a removal test: card 2 without Kiel Week × product group (−5 inputs).
- Both cards are judged against **card 2** by their own rule: at least 0.5 points better on the 21 holiday-related validation days (card 3) or on the 9 Kiel Week days (card 4), and not worse for groups 1–5 together. Card 1 is reported next to them. Whether a linear card replaces card 1 as the team's forecast is left to the team call.
- Shared code: an option `open_holiday_by_group` in `bakery/calendar_regression.py`, off by default, so card 2 is unchanged. Card 4 needs no code change (the model gets an empty list of Kiel Week dates).
**Reason:**
- Card 2 already contains the holiday flags and Kiel Week × group, so the cards' original "with vs without" would only remove them. Splitting the open-holiday flag tests what H5 found: bread −45 %, rolls +65 % on open holidays, which one shared flag (+30 %) averages out.
- Only the open-holiday flag is split, not the day before and the day after: 4 instead of about 14 more inputs, so less risk of fitting chance patterns (17 open holidays in the training years, 3 in the validation year).
- Kiel Week × group already has one effect per group in card 2, so the useful test is whether it earns its place.
**Alternatives considered:** card 3 as a removal test (card 2 without holiday flags); all three holiday flags per group (+14 inputs, higher overfitting risk).
**Note:** the cards were assigned with the original wording (2026-12-13); the team confirms the changed design.
**Decided by:** Thomas (2026-12-13)

## 2026-12-13: Kaggle rules checked again: team limit 4, external sources named in the README
**Canvas block:** 5, 6 (data and test year)
**Decision:**
- The Kaggle rules are summarised in [docs/kaggle-rules.md](docs/kaggle-rules.md), the team's reference for the competition.
- **Correction:** the team limit is **4 members**, not 5 as written in "Kaggle test file stays out of the public repository" (2026-12-06). Our team of 4 is within the limit; nothing else changes.
- Every additional public data source is named in the "Data" section of README.md, as the rules require. Added now: the consumer price index (card 7) and the computed Schleswig-Holstein holidays (cards 2 and 3).
- The submission file keeps the column names of `sample_submission.csv` (`id`, `Umsatz`), although the example on the Overview tab writes `umsatz`; Kaggle scored card 1's file in this format.
**Reason:** Thomas copied the Overview, Data and Rules tabs and compared them with the team's records; the rule on naming sources was not recorded yet.
**Alternatives considered:** committing the copied page text (rejected: the repository is public and the text is Kaggle's; a summary with a link is enough).
**Decided by:** Thomas (2026-12-13)

## 2026-12-13: Overall MAPE decides whether a card is adopted
**Canvas block:** 4, 9
**Decision:**
- A change is adopted if the validation MAPE for **product groups 1–5 together** is at least 0.5 points lower than the current forecast. It no longer has to be lower in each group (card 2) or in at least 3 of 5 groups (cards 5, 7, 9).
- The MAPE, MAE and bias **per group** are still reported for every card, so a group that gets worse stays visible.
- Unchanged: cards 3 and 4 (their own measure on holiday or Kiel Week days, and the overall MAPE not higher); card 6 (never adopted); seasonal bread (6) reported separately.
- Replaces the "good enough" part of the success criterion of 2026-11-17 and the 0.5-point rules of 2026-12-08 for cards 5, 7 and 9.
**Reason:** the operations manager plans the whole order, so the overall error matters most. With one validation year, "every group" can fail on one group by a small margin (card 2: bread 0.8 points worse while the total was 3.5 points better).
**Note:** this rule was changed **after** seeing the card 2 result. Card 2 is **not** judged again: its verdict (rejected, card 1 stays the forecast) stands. The new rule applies from cards 3–9 on.
**Alternatives considered:** keep "each of groups 1–5" (strict, but one group can block a clear overall gain); "at least 3 of 5 groups" (as cards 5, 7, 9 had).
**Decided by:** Annika (2026-12-13)

## 2026-12-13: Card 2 not adopted, card 1 stays the forecast
**Canvas block:** 4, 9
**Decision:** forecast verdict for card 2: **rejected**. The seasonal baseline (card 1) stays the team's forecast and the reference for the next cards.
**Reason:**
- The decision rule as written is not met. Card 2 was 3.5 points better for groups 1–5 together, but worse for bread (20.7 % vs 19.9 % MAPE), and the rule requires every group 1–5 to improve.
- It forecast too low in every group (bread −16.5 %), and the one trend would pull the Kaggle year even lower.
**Alternatives considered:** adopting card 2 because of the large gain overall (rejected: that would change the rule after seeing the result).
**Not affected:** Annika's version remains the team's card 2 (entry below). The finding verdict (accept/redo/drop) is not recorded yet. The numbers come from the preparation run, so there is no card 2 entry in `experiments/LOG.md`.
**Decided by:** team (week-6 session, 2026-12-13), recorded by Annika

## 2026-12-13: Card 2 version chosen; who takes cards 3–9
**Canvas block:** 9
**Decision:**
- **Card 2:** the team compared the members' card 2 versions and chose Annika's (log(turnover), month × group, one year trend, holiday flags, Kiel Week × group; see the next entry). Later cards build on this version.
- **Cards per person:** Thomas: cards 3 and 4 (holiday flags, Kiel Week). Prashant: cards 5 and 6 (typical weather, observed rain). Syed: card 7 (published inflation). Annika: card 9 (year-ago value).
- **Card 8** (rolls of M−1 for bread) is dropped.
**Reason:**
- Annika's version was the best of the team's card 2 versions.
- Card 8 needs rolls sales up to month M−1, which the Kaggle test year does not contain, so it cannot produce a Kaggle file.
**Validation result (Annika's preparation run, same 1,841 rows):** card 2 was better together (17.5 % vs 21.0 % MAPE, groups 1–5) but worse for bread (20.7 % vs 19.9 %). It also forecast too low in every group, mainly because the one trend (−4.4 %/year) extends a decline that stopped after 2015/16.
**Alternatives considered:** keeping card 8 with a fallback for the test year (rejected: no rolls sales there).
**Decided by:** team (week-6 session, 2026-12-13), recorded by Annika

## 2026-12-13: Card 2 (linear model): variables, target, trend and Kaggle coverage
**Canvas block:** 4, 6, 9
**Decision (Annika's choice):**
- **Variables:** weekday × product group, month × product group, one year trend, holiday flags (open holiday, day before, day after; Schleswig-Holstein), Kiel Week × product group. No sales-based inputs, no weather.
- **Target:** log(turnover); forecasts are back-transformed with exp() before MAPE and MAE.
- **Trend:** one straight-line trend for all groups, fitted on the training years and extended into the validation and test years.
- **Holidays:** Reformation Day (31 Oct) counts in 2017 and from 2018 on (permanent public holiday in Schleswig-Holstein since 2018). The Kaggle test file has no row on 2018-10-31, which fits.
- **Kaggle coverage:** every test ID can be predicted. All inputs come from the calendar; `kiwo.csv` covers Kiel Week 2019 (2019-06-22 – 06-30, 9 days, all with test rows); seasonal bread appears in the test year only in November and December, months it also has in training.
- **Kaggle file:** the model fitted on the training years only, as for card 1 (DECISIONS.md, 2026-12-06).
- **Decision rule:** unchanged (better than card 1 in each of groups 1–5 and at least 0.5 points better together, on the same 1,841 validation rows).
**Reason:**
- Month × group keeps card 1's group-specific season, so the comparison tests what is new (trend, holidays, Kiel Week), not a weaker season.
- The log target gives effects in % and no negative forecasts (the review lab's linear model on raw turnover gave some).
- One trend is the simplest way to test whether card 1's level bias can be corrected.
**Alternatives considered:**
- month for all groups together (weaker season);
- the minimal model without holidays and Kiel Week;
- raw turnover as target;
- a trend per product group (riskier when extended 2 years);
- no trend.
**Decided by:** Annika (2026-12-13); the team chose this version as card 2 in the week-6 session (2026-12-13)

## 2026-12-08: Experiment cards reviewed: Kaggle file in card 1, minimum gain 0.5 MAPE points
**Canvas block:** 4, 9
**Decision:**
- The Kaggle prediction file stays part of card 1 (end to end includes the final output format). Card 1 is done only when that file exists and its check is green.
- Every decision rule in cards 2–5 and 7–9 now needs a minimum gain of 0.5 MAPE points on the measure the card targets (groups 1–5 together, holiday days, Kiel Week days or bread). Card 6 is never adopted, so it has no rule to change.
- All nine cards are kept (card 9 stays optional). Only card 1 is run for now. No neural-network card yet.
- The baseline's level bias (rolls +10.6 %, cakes +7.9 %) does not get its own card for now; the team decides how to handle it (CANVAS, open questions).
**Reason:** with one validation year, very small differences can be chance; 0.5 points is a simple guard against adopting them.
**Alternatives considered:** a separate card 1b for the Kaggle file (rejected: card 1 should be complete); a recent-level baseline card before card 2 (left to the team); thresholds as written without a minimum gain.
**Decided by:** Annika (via `/to-experiments`); the team confirms the thresholds before card 2 is judged.

## 2026-12-06: Kaggle forecast from the training years only
**Canvas block:** 6, 7
**Decision:** The card 1 Kaggle prediction file uses the same baseline table as the validation run, fitted on the training years only (2013-07-01 – 2017-07-31).
**Reason:** the Kaggle file then comes from exactly the model whose validation error was measured (21.0 %); no second, unvalidated version.
**Alternatives considered:** refit on training + validation years (2013-07 – 2018-07): closer in time to the test year, but not validated. Can be revisited for the final model.
**Decided by:** Annika (meeting preparation, 2026-12-06; recorded 2026-12-08)

## 2026-12-06: Kaggle test file stays out of the public repository
**Canvas block:** 6, 7 (data and test year)
**Decision:** The Kaggle test file (and any other file from the competition's Data tab) is kept locally in `data/kaggle/`, which is gitignored. It is never committed or shared through the repository. Each team member joins the competition and downloads the file themselves.
**Reason:** The competition rules say: "You may use the provided sales and weather datasets only for your course project." They allow use, not publication, and our repository is public. Other rules noted: at most 5 team members, at most 5 submissions per day.
**Alternatives considered:** committing the file so the team has it automatically (rejected: the rules do not allow redistribution; everyone has to accept the rules anyway).
**Decided by:** Annika (rules checked on the competition page, 2026-12-06)

## 2026-12-06: Annika's time-series notebook (bread + rolls) accepted after review
**Canvas block:** 2, 6, 8 (descriptive; no model result)
**Decision:** Accept `1_DatasetCharacteristics/annika-time-series.ipynb` (product groups 1 bread and 2 rolls, training years only): trend, seasonality, autocorrelation, differencing, lag variables under the M−1 rule, and what this means for trusting a forecast.
**Review:** `/review-results`, two rounds, each with a separate validity and question reviewer.
- Round 1: 4 blocking findings, all wording, no numeric errors (trend misdescribed for rolls, unsupported test-year claim, week-5 question and H4 link missing).
- Round 2: 2 blocking findings. (1) The H4 paragraph claimed a raw-value relation the notebook never computed; the data shows the opposite: bread vs rolls correlate 0.24 day by day, 0.72 on weekly averages and 0.43 after weekday × month. (2) The bread lag-364 residual (0.05) was called "inside chance", but in-sample demeaning shifts the chance level below 0. A simulated chance range (−0.12 to −0.00) shows 0.05 is above chance.
- Both rounds recomputed every key number independently from the raw data: all reproduce, the 29–62-day lag rule is correct, and no validation or test data is used.
**Results relevant for the team:**
- Both groups fell once in 2015/16 (−11 % / −12 %). Bread has been level since; rolls kept falling more slowly.
- On Sundays, bread drops to 60 % of its average day while rolls rise to 134 %.
- Lag 7 is the strongest lag but is leakage. Lag 364 is the best lag allowed on every day, mainly for rolls.
- Open question for block 4: the seasonal baseline averaged over all training years is 11 % above the 2016/17 level for rolls (4 % for bread). Check its bias on the validation year.
**Alternatives considered:** a third full review round (not needed: round-2 fixes verified against the printed outputs).
**Decided by:** Annika

## 2026-11-30: Product group assignments

| Team member | Product group assignment |
|---|---|
| Prashant Kalathoki | Group 6 (Seasonal bread), confirmed |
| Annika | Groups 1 (Bread) + 2 (Rolls), confirmed 2026-12-06 |
| Syed | Pending confirmation |
| Thomas | Pending confirmation |

## 2026-11-29: Inflation source is the Destatis consumer price index for Germany
**Canvas block:** 6, 7
**Decision:** Use the Destatis consumer price index for Germany (table 61111-0002, overall index, 2020 = 100), downloaded through the open Bundesbank API, as the inflation source. Quarterly inflation = year-over-year change of the quarterly average index. A quarter counts as known from the 1st of the second month after it ends (`available_from`).
**Reason:** Official German statistics, as asked by the team. The Destatis GENESIS interface now requires a registered login (guest access refused); the Bundesbank republishes the same series without login.
**Alternatives considered:** Statistikamt Nord (Schleswig-Holstein index; closer to Kiel, not yet tried); Destatis GENESIS with a personal account (credentials must not be stored in the repository).
**Decided by:** Group 12 (resolves the open source question of Syed's feature)

## 2026-11-29: One feature per team member
**Canvas block:** 6, 7
**Decision:** Each team member builds one feature:
- **Prashant:** rain × season (winter Dec–Feb, spring Mar–May, summer Jun–Aug, autumn Sep–Nov). Observed rain only in the upper-limit experiment; main model only typical rain share per calendar week (training years).
- **Thomas:** weekday pattern × product type (everyday = groups 1–3, weekend = groups 4–5), compared per calendar week.
- **Annika:** relationship between bread (1) and rolls (2) turnover; analysis on training years, as a feature only from sales up to month M−1.
- **Syed:** quarterly inflation (consumer price index), lagged to the latest quarter published before the planning day.
**Reason:** Feature ideas of the team members; each checked against the known-in-advance boundary (block 6) with the leakage rules.
**Leakage notes:** same-day rolls turnover as input for bread, observed rain in the main model, and an inflation value not yet published on the planning day are not allowed.
**Open:** ~~source for inflation~~ and ~~meaning of "compared for each week individually"~~ (both resolved 2026-11-29: Thomas analyses the pattern within each week plus public-holiday effects, see CANVAS block 2, H5). Source for school holidays: team.
**Decided by:** Prashant (rain × season), Thomas (weekday × product type), Annika (bread vs rolls), Syed (inflation)

## 2026-11-22: Gaps in cloud cover and days without weather are left empty
**Canvas block:** 7
**Decision:** The 10 missing `Bewoelkung` values (2017-10-30 – 11-08) and the 3 sales dates without any weather (2016-12-11, 2017-10-04, 2017-10-05; 16 sales rows) stay empty (NA); no interpolation.
**Reason:** Team choice: do not invent weather values. Only relevant for the upper-limit experiment; models that cannot handle NA must say how they treat these rows.
**Alternatives considered:** linear interpolation from neighbouring days (recommended by the agent); dropping the rows.
**Decided by:** Group 12

## 2026-11-22: Missing weather code gets its own category
**Canvas block:** 7
**Decision:** `Wettercode` is not used for typical weather. In the upper-limit experiment, a missing code becomes its own category ("nothing notable reported").
**Reason:** Missingness is not random (clearer, warmer days: cloud cover 3.3 vs 5.3 octas, 15.4 vs 10.9 °C); the absence itself carries information.
**Alternatives considered:** drop the column; impute a code.
**Decided by:** Group 12

## 2026-11-22: Wind speed is dropped
**Canvas block:** 7
**Decision:** The column `Windgeschwindigkeit` is not used. There is no "bad weather" rule based on wind.
**Reason:** The unit is doubtful (daily means up to 35 "m/s") and the proposed rule (wind > 10 and no weather code) would flag 200 days with a threshold near the median.
**Alternatives considered:** use as relative scale; bad-weather rule wind > 10 (see superseded entry below).
**Decided by:** Group 12
**Consequence:** supersedes "Wind speed and 'bad weather' rule" (2026-11-22).

## 2026-11-22: Checks for block 8
**Canvas block:** 8
**Decision:** Keep all 10 proposed checks (listed in CANVAS.md block 8): raw-data shape and keys, no missing/non-positive turnover, join keeps 9,334 rows, Kiel Week flag 0/1 with 45 dates, seasonal bread only Oct–Jan, closed days never forecast, split boundaries, sales features only up to month M−1, training-only fitting, weekday order Monday–Sunday.
**Reason:** Each one protects a fact the analysis depends on; a failure means stop and look.
**Alternatives considered:** a subset (would leave the leakage rules unchecked).
**Decided by:** Group 12

## 2026-11-22: Limits of the data (block 2): unplanned closures, unknown reason for missing confectionery
**Canvas block:** 2, 1
**Decision:** The 12 days without sales that are not public holidays are treated as **unplanned closures**. The reason why confectionery rows are missing on 53 days is **unknown**. Both are recorded as things the data cannot answer.
**Reason:** No information from the bakery explains them.
**Consequence:** refines block 1 "closed days are known to the manager": this holds for public holidays only; unplanned closures can happen and cannot be forecast.
**Decided by:** Group 12

## 2026-11-22: Encoding of product group and weekday
**Canvas block:** 7
**Decision:** Product group and weekday (Monday–Sunday) are encoded as categories (one dummy column per value), not as numbers.
**Reason:** The codes 1–6 and 0–6 are labels, not quantities; as numbers a linear model would assume e.g. that group 4 lies "between" groups 3 and 5.
**Alternatives considered:** numeric codes (false ordering); separate model per group (possible later as an experiment).
**Decided by:** Group 12

## 2026-11-22: Wind speed and "bad weather" rule (SUPERSEDED: wind speed is dropped, see above)
**Canvas block:** 7
**Decision:** Wind speed is used as given (unit doubtful, no conversion). A day counts as **bad weather** if wind speed > 10 and no further weather information is available (interpreted as: `Wettercode` missing).
**Reason:** Team rule: strong wind is the only remaining signal on days without a weather code.
**Evidence:** in the sales period this flags 200 of the 463 days without a weather code (884 of 1,854 days have wind > 10, so > 10 is close to the median).
**Limit:** based on observed weather, so usable only in the upper-limit experiment (block 6); the unit of wind speed is uncertain.
**Decided by:** Group 12

## 2026-11-22: Typical weather from training years only
**Canvas block:** 6, 7
**Decision:** "Typical weather" = average per calendar week, computed on the training years (2013-07-01 – 2017-07-31) only.
**Reason:** Calendar week is known in advance; using validation or test years would leak.
**Alternatives considered:** monthly average (coarser); no weather at all (still an option for the main result).
**Decided by:** Group 12

## 2026-11-22: Extreme values are kept
**Canvas block:** 7
**Decision:** Keep all extreme values (e.g. cakes on 31 Dec ≈ 1,880, rolls/croissants on 2014-05-05 and 2013-08-03, confectionery on February Sundays) as real demand; capture New Year's Eve with a calendar feature.
**Reason:** They are plausible high-demand days; capping or removing them would make the model underestimate exactly these days.
**Alternatives considered:** capping (winsorising); removing.
**Decided by:** Group 12

## 2026-11-22: Closed days are not forecast
**Canvas block:** 1, 7
**Decision:** All 38 days without sales (26 public holidays, 12 unplanned closures) have no row and are not forecast.
**Reason:** No sales to learn from or to evaluate; the 12 non-holiday closures are recorded as a limit.
**Alternatives considered:** flagging days before/after a closure (only 12 cases).
**Decided by:** Group 12

## 2026-11-22: Seasonal-bread season is known in advance
**Canvas block:** 6, 7
**Decision:** The seasonal-bread season counts as known in advance. Forecast group 6 only on days that have a row (or appear in the Kaggle test file).
**Reason:** The manager decides when seasonal bread is offered; season start (24 Oct – 3 Nov) and end (27 Dec – 6 Jan) vary by year.
**Alternatives considered:** fixed window 24 Oct – 6 Jan (would create in-window days without sales).
**Decided by:** Group 12

## 2026-11-22: Missing confectionery rows are not filled
**Canvas block:** 7
**Decision:** The 53 opening days without a confectionery (group 4) row stay without a row: not used for training, not forecast, not in the MAPE.
**Reason:** The gaps fall on busier-than-usual days (groups 1–3: 860 vs 683), so they are not zero demand; filling with 0 or an estimate would invent data, and MAPE is undefined at 0.
**Alternatives considered:** fill with 0; fill with weekday average.
**Decided by:** Group 12

## 2026-11-22: Left join of weather and Kiel Week onto sales
**Canvas block:** 7
**Decision:** Join `wetter.csv` and `kiwo.csv` onto the sales data with a left join on `Datum` (`how="left"`), so every sales row stays. Days without a Kiel Week entry get `KielerWoche` = 0.
**Reason:** Sales rows are the unit we forecast; no sales day may be lost or duplicated. Checked: the join keeps all 9,334 rows; 16 rows (3 dates) get no weather.
**Alternatives considered:** inner join (would drop the 16 sales rows without weather); outer join (would add weather-only days without sales).
**Decided by:** Group 12

## 2026-11-17: Time-based split with one validation year
**Canvas block:** 7
**Decision:** Training 2013-07-01 – 2017-07-31; validation 2017-08-01 – 2018-07-31; test = Kaggle year, used once at the end. No shuffling across time.
**Reason:** One full validation year covers all seasons and mirrors the length of the Kaggle test year.
**Alternatives considered:** last 3 months as validation (misses most seasons).
**Decided by:** Group 12
**Limit:** the validation year has only one Kiel Week and one seasonal-bread season.

## 2026-11-17: Known in advance: calendar yes, observed weather only as an upper-limit experiment
**Canvas block:** 6
**Decision:** Calendar, holidays, school holidays and Kiel Week dates may be used. Sales only up to the last day of month M−1 for days in month M+1. Main result without observed weather (no weather or typical weather); observed weather only in a separate experiment, reported as an upper limit.
**Reason:** The manager cannot know actual weather 4–8 weeks ahead; calendar events are published in advance.
**Alternatives considered:** observed weather in the main model (leakage for the real plan, although the Kaggle test data includes it).
**Decided by:** Group 12

## 2026-11-17: Seasonal baseline replaces "same weekday last week"
**Canvas block:** 4
**Decision:** Baseline = average turnover per product group × weekday × month, computed on training years only.
**Reason:** "Same weekday last week" is not available 4–8 weeks ahead; the average is stable and captures weekly and seasonal patterns.
**Alternatives considered:** same weekday in the same week one year earlier (depends on single random days).
**Decided by:** Group 12

## 2026-11-17: Monthly planning, one month ahead
**Canvas block:** 1, 6
**Decision:** On the 1st of month M the manager plans all opening days of month M+1. Sales up to the planning day are known.
**Reason:** A monthly plan is realistic for ordering and staff scheduling and still allows recent sales as input.
**Alternatives considered:** once a year for 12 months (Kaggle setting, no recent sales).
**Decided by:** Group 12
**Consequence:** refines "Forecast is made weeks to months ahead, without recent sales" (2026-11-17): sales up to the planning day are now available.

## 2026-11-17: Success criterion and metrics
**Canvas block:** 4
**Decision:** Main metric MAPE per product group, with MAE alongside. Under- and over-forecasts count equally. Good enough = lower MAPE than the naive baseline in each of product groups 1–5 on validation data; seasonal bread reported separately.
**Reason:** MAPE is the course requirement; MAE shows the error in turnover, which small groups' percentages exaggerate. No cost data for sold-out vs. leftovers.
**Alternatives considered:** MAPE only (misleading for small groups); asymmetric loss (needs cost data we lack).
**Decided by:** Group 12

## 2026-11-17: Audiences
**Canvas block:** 3
**Decision:** Operations manager gets a plain table/chart with the typical error; technical readers get notebooks, README and the baseline comparison.
**Reason:** The manager acts on numbers, not on models; the course assesses the method.
**Alternatives considered:** one shared report for both (too technical for the manager, too thin for reviewers).
**Decided by:** Group 12

## 2026-11-17: Forecast is made weeks to months ahead, without recent sales
**Canvas block:** 1, 6
**Decision:** The forecast is made weeks to months ahead of the forecast day; no sales after the planning moment are available.
**Reason:** Matches the course's Kaggle setting (test year Aug 2018 – Jul 2019 comes without sales).
**Alternatives considered:** 1 day ahead ("tomorrow"); 7 days ahead. Both would allow recent sales as input.
**Decided by:** Group 12
**Consequence:** supersedes the baseline "same weekday last week" (2026-11-17), which needs last week's sales. Replacement: see next round.

## 2026-11-17: Naive baseline is "same weekday last week"
**Canvas block:** 1, 4
**Decision:** The baseline to beat is the turnover of the same product group on the same weekday one week earlier. It stands in for the manager's current practice.
**Reason:** It is the simplest rule a real manager would use and can be computed from the data.
**Alternatives considered:** average of recent weeks (less common in practice); gut feeling (cannot be reproduced).
**Decided by:** Group 12

## 2026-11-17: Scope is one branch, six product groups, opening days only
**Canvas block:** 1
**Decision:** Forecast all six product groups; seasonal bread only in its Oct–Jan season; no forecasts for closed days.
**Reason:** The manager knows in advance when seasonal bread is on offer and when the branch is closed.
**Alternatives considered:** forecasting closed days as zero (adds no value for the decision).
**Decided by:** Group 12

## 2026-11-17: Deliver a turnover forecast, not baking quantities
**Canvas block:** 1, 2
**Decision:** We forecast turnover per product group and day; the manager converts it into baking quantities.
**Reason:** The data contains turnover only, no piece counts, prices or waste.
**Alternatives considered:** quantities in pieces (no data); forecast plus safety margin (needs leftover vs. sold-out costs; parked).
**Decided by:** Group 12
