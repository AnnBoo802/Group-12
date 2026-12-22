# Agentic Data Science Canvas

**Project:** Group 12 – Bakery sales forecast
**Team (GitHub usernames):** aqibzaidi35, AnnBoo802, kalathokiprashant30-dotcom
**Version:** 2026-11-17

> Owners: 👤 human decides · 🤖 agent drafts, human approves.
> Keep each block short. Details go in linked files; decisions go in `DECISIONS.md`.

---

## Problem

### 1. Decision 👤
<!-- Who decides what, when and how often? What happens today without this analysis? -->
**Decision:** each month, the operations manager plans how much of each product group to bake on every opening day of the following month. (Original question: *how much of each product group should we bake for tomorrow?*)
- **Who / what:** the operations manager of one branch decides how much to bake per product group (all six; seasonal bread only in its Oct–Jan season).
- **What we deliver:** a forecast of the **turnover** per product group per opening day. The manager converts it into baking quantities (we have no piece counts or prices).
- **When / how often:** once a month. On the 1st of month M the manager plans every opening day of month M+1 (lead time about 4–8 weeks). Sales up to the planning day are known.
- **Closed days** (holidays without sales) are known to the manager and are not forecast. Unplanned closures (12 days in the data) are not known in advance (see block 2).
- **Today, without this analysis:** the manager uses typical values per product group, weekday and month (team assumption, stands in for the real practice; see seasonal baseline in block 4).

### 2. Questions 👤
<!-- The analysis questions that would change the decision. For each: what the data can answer, and what it cannot. -->
- **Main question:** what turnover will each product group reach on a given opening day, as known on the 1st of the month before (sales up to that day available)?
- **Hypothesis 1:** on rainy days the bakery sells less than on dry days.
- **The data cannot answer:** quantities in pieces (only turnover); demand above what was baked (sold-out days look like low demand); cost of leftovers (no waste data); other branches (one branch only).
- **Also cannot answer:** unplanned closures (12 non-holiday days without sales) cannot be foreseen; why confectionery has no row on 53 days is unknown.
- **Thin evidence:** Kiel Week (5 occurrences, 2014–2018) and seasonal bread (5 seasons) rest on 5 cases each.
- **Tested hypotheses (2026-11-22):** training years only (2013-07-01 – 2017-07-31); daily turnover of groups 1–5 on the 1,409 days with all five groups; regression on log turnover with weekday, month and year held fixed (effects in %, 95 % confidence interval).
  - **H1 Rain → less sales: confirmed, small.** About −2 % on rainy days (CI −3.7 to −0.6 %); the same with only days that have a weather code, and with temperature added (temperature itself: +0.1 % per °C, no effect). By group: bread −4.6 %, croissants −2.9 %, cakes −2.6 %; rolls (−1.2 %) and confectionery (−0.1 %) show no clear difference. Raw averages hide it (rain 1,031 vs dry 1,024) because the season matters far more. Rain = WMO rain, drizzle or shower codes. *Limit:* observed weather, not known in advance → upper-limit experiment only.
  - **H2 Kiel Week → more sales: confirmed.** About +15 % (CI +9 to +20 %). Every year shows it vs the same weekdays 3 weeks before and after: 2014 +10 %, 2015 +13 %, 2016 +10 %, 2017 +8 %. By group: croissants +24 %, rolls +19 %, cakes +7 %; bread (+8 %) and confectionery (+10 %) not clearly different from zero. *Limit:* only 4 Kiel Weeks (34 days) in the training years.
  - **H3 Higher sales in autumn and winter: rejected; the opposite holds.** Mean daily turnover: summer 1,304, autumn 1,013, spring 987, winter 892. Compared with summer (weekday and year fixed): autumn −24 %, winter −32 %; autumn equals spring (−0.3 %), winter about −11 % below spring. Peak in July/August (1,312 / 1,465), low in November–January (858–884); unchanged without 24–31 Dec. Croissants and rolls drive the summer peak (croissants 242 summer vs 110 winter); only confectionery is higher in winter (100 vs 82). Seasonal bread (about 60–80 per day) does not change the pattern. Why sales peak in summer (e.g. tourists) is not in the data.
  - **H4 Rolls predict bread in the next days (Annika, 2026-11-29): yes, statistically, but too little to matter, and not usable in our setting.** Training years, 1,462 days; deviations from the usual level per weekday × month. Bread and rolls move **together**, not against each other (same-day correlation of deviations +0.40), so no sign that customers switch from bread to rolls. A busy rolls day goes with more bread on the following 1–4 opening days, even beyond bread's own value (coefficient +0.43 at 1 day, +0.27 at 4 days; p < 0.001). Forecast gain on a hold-out year (2016-08 – 2017-07) is small: error 0.184 → 0.181 log points at 1 day (about 2 % lower), none from day 5 on. **In our setting** (rolls up to month M−1 → bread in month M+1) rolls add nothing (47 months, p = 0.77, R² 0.530 → 0.531).
  - **H5 Weekly pattern and holidays (Thomas, 2026-11-29).** Training years. *Weekly pattern:* each day as % of its own calendar week's average day (174 complete weeks without holiday or closure; 147 for confectionery); 95 % CI about ±1–6 points.
    - **More confectionery on the weekend: confirmed, but only on Sunday.** Sunday 161 %, Saturday 97 %, Mon–Fri 84–91 %. Weekend share of the week: 37 % (28.6 % if flat). Rolls (Sun 140 %) and croissants (Sun 133 %) also peak on the weekend; cakes moderately (Sat 112 %, Sun 115 %).
    - **More bread at the start of the week: only Monday.** Bread is lowest on Sunday (61 %) and high on Monday (113 %), but Tuesday (97 %) is normal and Thursday (111 %) and Saturday (118 %) are just as high. Mon+Tue vs Wed–Fri: +2.0 ± 2.4 points, not clear. Bread is the only group that sells *less* on the weekend (−15 points).
    - **Holidays ("blocked days for shopping"), regression with weekday, month, year fixed; public holidays SH computed from fixed dates and Easter.** The bakery opened on 17 of 36 holidays (Easter Monday, Ascension, Whit Monday, 3 Oct, 1 May 2016). **Open holiday looks like a Sunday:** bread −45 %, rolls +65 %, croissants +67 %, confectionery +78 %. **Day before a holiday:** total +25 % (+19 % without 20 Dec – 2 Jan), bread +33–50 %. **Day after a holiday:** total +12–14 %, mainly bread, rolls, croissants. **First opening day after a closure:** total +23–30 %. *Limit:* about 17–32 cases per effect (4 per holiday and year); unplanned closures are not known in advance, so only the "after a public holiday" version can be a feature.
  - **H6 Rain × season (Prashant, 2026-11-29): rain lowers sales mainly in winter.** Regression with weekday, month, year, Kiel Week fixed; 1,408 days. Winter −5.3 % (CI −8.7 to −1.9); spring −3.2 % (CI −7.0 to +0.7) and autumn −1.8 % (CI −4.1 to +0.5) not clearly different from 0; summer +1.6 % (CI −1.3 to +4.6). Seasons differ (F-test p = 0.015). Bread reacts most (winter −8 %, spring −7 %, autumn −5 %), rolls hardly at all; confectionery sells more on rainy summer days (+9 %). The allowed version (typical rain share per calendar week) adds nothing (R² 0.7078 → 0.7080, p = 0.43). *Consequence:* rain × season only in the upper-limit experiment.
  - **H7 Quarterly inflation (Syed, 2026-11-29): goes with turnover mostly through the time trend; almost no forecast gain.** Only inflation published before each planning day (leakage check passed); 17 quarters, cluster-robust CIs. Without trend: +9.2 % turnover per +1 point inflation (CI +4.2 to +14.6); with a linear trend: +3.5 % (CI +0.8 to +6.2, p = 0.01). Hold-out year 2016-08 – 2017-07: MAPE 11.09 % without vs 11.02 % with inflation. *Limit:* low, slowly moving inflation (0–2 %) overlapping with the trend.
  - **Notebooks:** `1_DatasetCharacteristics/feature_rain_season.ipynb` (H6), `feature_weekday_holidays.ipynb` (H5), `feature_bread_rolls.ipynb` (H4), `feature_inflation.ipynb` (H7).
  - **Consequence:** calendar (month/season, weekday) and Kiel Week carry the strongest signal and are known in advance; rain adds about 2 %, and only in the upper-limit experiment.

### 3. Audiences 👤
<!-- Who receives which result, in which form? At least: the decision-maker and the technical reader. -->
- **Operations manager (decision-maker):** table or chart per day and product group, typical error in plain words ("usually off by about X %"), no model details.
- **Technical readers (course instructors, other teams):** notebooks, README with errors per product group, comparison to both baselines.

### 4. Success 👤
<!-- Metric(s), the baseline to beat, what is good enough to act on. Which errors are worse than others? -->
**Analysis plan:** [GitHub issue #2](https://github.com/AnnBoo802/Group-12/issues/2) (label `analysis-plan`, 2026-11-29; local copy [issues/plan-bakery-forecast.md](issues/plan-bakery-forecast.md)): hypotheses 1–7 with decision rules on the validation year.
- **Metrics:** MAPE per product group (main, course requirement) and MAE in turnover alongside (shows what an error means in money terms).
- **Error direction:** too low (sold out) and too high (leftovers) are weighted equally, because their costs are unknown. Limit: the manager may need a safety margin on top.
- **Good enough:** MAPE for product groups 1–5 together at least 0.5 points lower than the seasonal baseline on validation data (changed 2026-12-13, DECISIONS.md; before: lower in each of groups 1–5). The MAPE per group is still reported, so a group that gets worse stays visible. Seasonal bread (6) is reported separately (only 5 seasons).
- **Segments to check:** product group, weekday, holidays, Kiel Week (only 5 occurrences: report with that limit).
- **Baseline to beat:** seasonal baseline = average turnover per product group × weekday × month, computed on the training years only. Second reference: linear regression (course requirement).
- **Plan:** [Monthly bakery sales forecast plan](issues/plan-monthly-bakery-sales-forecast.md)

---

## Data and method

### 5. Data 🤖
<!-- Sources, unit of observation, period covered, keys, known gaps. Link the data fact sheet. -->
See the [data fact sheet](docs/data-fact-sheet.md) for source coverage, missing values, and join results.

- **Sales:** 9,334 rows, one per product group × opening day, 2013-07-01 – 2018-07-31; key (`Datum`, `Warengruppe`) unique; no NAs. 1,819 opening days; 38 days without sales (26 public holidays, 12 others of unknown cause).
- **Gaps:** confectionery has no row on 53 opening days, mostly in 2013–14 and late December. Sales across groups 1–3 are higher on those days. Seasonal bread has sales on 292 of 596 recorded opening days in October–January. Its observed season starts between 24 Oct and 3 Nov and ends between 27 Dec and 6 Jan.
- **Weather:** 2012 – 2019-08-01, one row per date; 3 sales dates without weather; `Wettercode` missing on 669 days (not at random: clearer, warmer days); cloud cover missing on 10 consecutive validation days; wind-speed unit doubtful. Observed values only.
- **Kiel Week:** 9 days per year 2012–2019; 5 Kiel Weeks (45 days) inside the sales period.
- **Join:** left join on `Datum` keeps 9,334 rows; Kiel Week NA → 0.

### 6. Known in advance 👤
<!-- What information is available at the moment the result is needed? Everything else is leakage. -->
**Analysis plan:** [GitHub issue #2](https://github.com/AnnBoo802/Group-12/issues/2) (label `analysis-plan`, 2026-11-29; local copy [issues/plan-bakery-forecast.md](issues/plan-bakery-forecast.md)): leakage boundary and the seven hypotheses with decision rules.
**Moment:** the 1st of month M; the forecast covers all opening days of month M+1.
- **Plan:** [Monthly bakery sales forecast plan](issues/plan-monthly-bakery-sales-forecast.md)
- **Known:** calendar (date, weekday, month, year); public holidays and school holidays (published years ahead; external source, not yet chosen); Kiel Week dates; seasonal-bread season; closed days.
- **Known up to the planning day only:** sales. For a day in month M+1, sales-based features may use data **up to the last day of month M−1** at most, never later (e.g. no "same weekday last week").
- **Not known:** actual weather. The main result uses no weather or typical weather (e.g. average temperature of the calendar week). Observed weather only in a separate experiment, reported as an upper limit ("if the weather were known exactly").
- **Not known:** any value from month M+1 itself, or from month M after the planning day.

**Planned features (2026-11-29), checked against this boundary:**
| Feature | Owner | Known in advance? |
|---|---|---|
| **Rain × season**: does rain lower sales in every season (winter Dec–Feb, spring Mar–May, summer Jun–Aug, autumn Sep–Nov)? | Prashant | ⚠️ Observed rain is **not** known → upper-limit experiment only. For the main model only a *typical* rain value is allowed (share of rainy days per calendar week, training years only). |
| **Weekday pattern × product group + holidays**: patterns within each week (confectionery on the weekend, bread after the weekend); effect of public holidays ("blocked days for shopping"): open holiday, day before, day after | Thomas | ✅ Weekday, product group and public holidays are calendar facts, known years ahead. ❌ Not allowed as a feature: a day's share of *its own* week's actual turnover (only used for the analysis, H5), and "first day after an unplanned closure" (not known in advance). |
| **Bread vs rolls relationship**: does rolls turnover rise when bread falls? | Annika | ❌ Same-day rolls turnover as input for bread is leakage (same-day sales of another product). ✅ As an analysis (training years), or as a feature from sales up to month M−1 (e.g. rolls/bread ratio in month M−1). Turnover only, not piece counts. |
| **Quarterly inflation**: does consumer-price inflation affect turnover? | Syed | ⚠️ Only the latest quarter **published** before the planning day may be used (publication delay of a few weeks). The quarter that contains month M+1 is not known. Rule in the data: use a quarter only if `available_from` ≤ planning day. |

### 7. Data decisions 👤
<!-- Joins, missing values, encodings, exclusions, each with a reason. Link the entries in DECISIONS.md. -->
**Analysis plan:** [GitHub issue #2](https://github.com/AnnBoo802/Group-12/issues/2) (label `analysis-plan`, 2026-11-29; local copy [issues/plan-bakery-forecast.md](issues/plan-bakery-forecast.md)): all data kept; missing values analysed by the team by hand.
- **Split (time-based, see DECISIONS.md):** training 2013-07-01 – 2017-07-31; validation 2017-08-01 – 2018-07-31; test = Kaggle year 2018-08-01 – 2019-07-31, used once at the end. Learned transformations are fitted on training data only.
- **Plan:** [Monthly bakery sales forecast plan](issues/plan-monthly-bakery-sales-forecast.md)
- **Join (see DECISIONS.md):** left join of weather and Kiel Week onto sales on `Datum`; every sales row stays (9,334); missing `KielerWoche` → 0.
- **Missing confectionery rows (53 days):** not filled; not trained on, not forecast, not in MAPE.
- **Seasonal bread:** season known in advance; forecast only days with a row / Kaggle test id.
- **Closed days (38):** no row, not forecast.
- **Extreme values:** kept; New Year's Eve as calendar feature.
- **Typical weather:** calendar-week average from training years only.
- **Wind speed:** dropped (unit doubtful); no bad-weather rule.
- **Weather gaps (upper-limit experiment only):** missing `Wettercode` = own category; the 10 cloud-cover gaps and 3 days without weather stay empty (NA).
- **Encoding:** product group and weekday (Mon–Sun) as categories (dummy columns).
- **Features (2026-11-29, see DECISIONS.md):**
  - **Rain × season** (decided by Prashant): source `wetter.csv`, rain = WMO rain/drizzle/shower codes (50–69, 80–99 without snow 70–79, 85–86); missing code = own category; season = winter Dec–Feb, spring Mar–May, summer Jun–Aug, autumn Sep–Nov. Encoding: interaction rain flag × season (one-hot). Main model: typical rain share per calendar week from training years; observed rain only in the upper-limit experiment.
  - **Weekday × product type + holidays** (decided by Thomas): source sales + calendar; public holidays Schleswig-Holstein computed from fixed dates and Easter (`dateutil.easter`, already installed with pandas). Encoding: interaction weekday (Mon–Sun, one-hot) × product group (H5 shows the groups differ more than the "everyday 1–3 / weekend 4–5" split: bread falls on Sunday, rolls and croissants rise); holiday flags: open holiday, day before a holiday, day after a holiday (binary). School holidays still need a source.
  - **Bread vs rolls** (decided by Annika): source sales, groups 1 and 2. Analysis on training years: correlation of the deviations from the seasonal baseline (otherwise both rise together with weekday and season). As a feature only from data up to month M−1.
  - **Quarterly inflation** (decided by Syed; source chosen 2026-11-29): consumer price index Germany (Destatis, table 61111-0002, via the Bundesbank API; see AGENTS.md), file `data/external/inflation_germany_quarterly.csv` from `0_DataPreparation/inflation_destatis.ipynb`. Inflation = change of the quarterly average index vs the same quarter one year earlier (%). Encoding: numeric, latest quarter with `available_from` ≤ planning day (a quarter counts as published from the 1st of the second month after it ends). Range 2013–2019: 0.0 – 2.0 %. Limit: about 16 quarters in the training years, overlaps with the time trend; index in today's base year (2020 = 100), not the figures known at the time.

### 8. Checks 🤖
<!-- Checkpoints and the invariants that must hold at each (row counts, keys, date ranges, IDs, baseline). Link checks/. -->
**Analysis plan:** [GitHub issue #2](https://github.com/AnnBoo802/Group-12/issues/2) (label `analysis-plan`, 2026-11-29; local copy [issues/plan-bakery-forecast.md](issues/plan-bakery-forecast.md)): checkpoints 1–6 confirmed by the team; the Kaggle template check was added with card 1 (check 11, 2026-12-08).
Run with `uv run python -m pytest checks`. ✅ marks checks implemented in [checks/](checks/).
- **Plan:** [Monthly bakery sales forecast plan](issues/plan-monthly-bakery-sales-forecast.md)

1. ✅ Raw sales: 9,334 rows; (`Datum`, `Warengruppe`) unique; `id` = YYMMDD + group; product groups 1–6; dates 2013-07-01 – 2018-07-31.
2. ✅ No missing or ≤ 0 `Umsatz`.
3. ✅ Every join keeps exactly 9,334 rows.
4. ✅ `KielerWoche` only 0/1 after the join; 45 Kiel Week dates in the sales period.
5. ✅ Group 6 rows only in Oct–Jan.
6. ✅ The 38 closed days have no rows, and none of them is forecast (validation predictions, `test_baseline.py`).
7. ✅ Split: training max 2017-07-31; validation 2017-08-01 – 2018-07-31; no overlap; 7,493 + 1,841 rows (`test_split_and_planning.py`).
8. ✅ (rule) Sales-based features for a day in month M+1 use data up to the last day of month M−1 only. The rule, hand-counted cases and the guard `bakery.planning.assert_known_on_planning_day` are tested. Apply the guard to every sales feature when it is added (cards 8, 9).
9. ✅ (baseline) The seasonal baseline uses training dates only: it refuses validation rows and does not change when validation sales change (`test_baseline.py`). Typical weather and other fitted steps follow with their cards.
10. ✅ Weekday order in outputs is Monday–Sunday (`bakery.metrics.by_weekday`, `test_baseline.py`).
11. ✅ Kaggle file: test IDs encode date + group and lie after the validation year; the submission has the IDs and columns of `sample_submission.csv` in the same order, no gaps, all above 0; 20 forecasts recomputed by hand from training rows (`test_kaggle_submission.py`; skipped on laptops without the Kaggle files).

Shared code for notebooks and checks: [bakery/](bakery/) (split dates, M−1 rule, seasonal baseline, metrics).

---

## Evidence and action

### 9. Experiments 🤖
<!-- Experiment cards and their status; best result so far vs. baseline. Link experiments/LOG.md. -->
Cards from the analysis plan (2026-12-06, approved by Annika for the team); one file per card in [issues/](issues/). Log: [experiments/LOG.md](experiments/LOG.md).

| Card | Change | Blocked by | Status |
|---|---|---|---|
| [1 Seasonal baseline, end to end](issues/01-seasonal-baseline-end-to-end.md) | reference | none | ✅ done 2026-12-08: validation run 2026-12-06 (team compared, same checks and score); Kaggle prediction file 2026-12-08 (local, gitignored). |
| [2 Calendar regression (H1)](issues/02-calendar-regression.md) | model: linear regression on log(turnover), weekday × group, month × group, one year trend, holiday flags, Kiel Week × group | 1 | run 2026-12-13 (`3_Model/card2_calendar_regression.ipynb`): groups 1–5 17.50 % vs 21.03 %, bread 20.71 % vs 19.91 %. Forecast: rejected, card 1 stays the forecast (team). Finding: open (review not run) |
| [3 Open-holiday flag per product group (H2)](issues/03-holiday-flags.md) | card 2 + open-holiday flag per group instead of one shared flag (+4 inputs) | 2 | run 2026-12-13 (Thomas, `3_Model/card3_open_holiday_by_group.ipynb`): holiday-related days 21.84 % vs card 2 26.28 %; groups 1–5 17.19 % vs 17.50 %. Forecast: adopted by the card's rule (linear model only; card 1 stays the forecast). Finding: accept. Kaggle 0.23969 (worse than card 1, trend, see LOG 2026-12-15). |
| [4 Kiel Week, removal test (H3)](issues/04-kiel-week.md) | card 2 − Kiel Week × group (−5 inputs) | 2 | run 2026-12-13 (Thomas, `3_Model/card4_kiel_week_removal.ipynb`): Kiel Week days 19.62 % with vs 24.40 % without; groups 1–5 17.50 % vs 17.55 %. Forecast: keep Kiel Week. Finding: accept |
| [5 Typical weather (H4)](issues/05-typical-weather.md) | + typical weather | 2 | open (Prashant) |
| [6 Observed rain × season (H5), upper limit only](issues/06-observed-rain-upper-limit.md) | + observed weather | 2 | open (Prashant) |
| [7 Published inflation (H6)](issues/07-published-inflation.md) | + inflation | 2 | ❌ dropped/inconclusive 2026-12-13: 17.566% vs Annika's card 2 17.504%; gain −0.062 points, below the 0.5-point rule. |
| [8 Rolls of M−1 for bread (H7)](issues/08-rolls-for-bread.md) | + rolls feature | 2 | dropped by the team (2026-12-13) |
| [9 Year-ago value (optional)](issues/09-year-ago-level.md) | + lag 364 / last year's month | 2 | open (Annika) |
| [10 Level fix](issues/10-level-fix.md) | card 3 with the trend replaced: A frozen, B published CPI, C recent level per group | 3 | run 2026-12-19 (Thomas, `3_Model/card10_level_fix.ipynb`): groups 1–5 A 17.01 %, B 17.45 %, C 16.97 % vs card 3 17.19 %. Forecast: rejected (best gain 0.23, 0.5 needed). Gap test A 17.76 % vs card 3 18.23 %; Kaggle-year level A −5 %, C −3 %, B −17 %, card 3 −11 % vs 2017/18. **Team choice (2026-12-19): A becomes the linear model** (after the result, DECISIONS.md); file `3_Model/predictions/card10_frozen_trend_validation.csv`. Kaggle (A, 2026-12-22): **0.21108** vs card 3 0.23969. Finding: **accept** (`/review-results` 2026-12-22); A confirmed as the linear model (DECISIONS.md 2026-12-22, team call to confirm) |
| [11 Neural network](issues/11-neural-network.md) | model: dense network 64 → 32 → 1 on card 10 A's 113 inputs, seeds 0, 1, 2, early stopping | 10 | run 2026-12-19 (Thomas, `3_Model/card11_neural_network.ipynb`): debug sequence passed, regime overfitting (stopped by early stopping). Average of 3 seeds 16.75 % (16.73 / 16.57 / 16.95) vs card 10 A 17.01 %. Forecast: rejected (16.51 % needed). Kaggle file written, not uploaded. Finding: **accept** (Thomas, 2026-12-19; review: no blocking finding) |
| [12 Base network for the tuning cards](issues/12-network-base.md) | course reference network with a fixed Normalization layer (BatchNormalization replaced, DECISIONS.md), 2 × 16 ReLU, batch 32, ≤ 300 epochs, early stopping patience 20, standardised sales in euros; card 10 A's inputs; seeds 0, 1, 2; folder `3_Model/card-12-network-base/` | 10 | run 2026-12-19 (Thomas, `3_Model/card-12-network-base/card12_network_base.ipynb`, 15 of 15 runs): BatchNormalization failed the debug sequence (validation 26.6 % at best, training/forecasting mode mismatch) → replaced by a fixed `Normalization` layer adapted on the training rows (DECISIONS.md). Debug passed, regime mild overfitting. Seeds 18.06 / 18.11 / 18.41 → **18.19 %**, spread 0.36: **not better than card 10 A** (17.01 %); no group better beyond its seed spread. Known limit: can forecast below 0 € (1 validation row, 1 Kaggle row; kept). **Base for the lever cards: 18.19 %, spread 0.36** (inputs: Prashant or Annika, learning rate / batch size / epochs: Thomas, size: Aqib, regularisation: Prashant or Annika; 15 runs each) |

**Validation MAPE % of all cards run so far** (2017-08-01 – 2018-07-31, same 1,841 rows; recomputed 2026-12-19 from the committed prediction files; lower is better; groups 1–5 together decides, seasonal bread is reported separately):

| Card | Bread | Rolls | Croissants | Confectionery | Cakes | **Groups 1–5** | Seasonal bread |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 Seasonal baseline (reference) | 19.91 | 18.87 | 21.03 | 25.66 | 19.68 | **21.03** | 54.31 |
| 2 Calendar regression | 20.71 | 11.69 | 18.07 | 23.33 | 13.72 | **17.50** | 46.43 |
| 3 Holiday flag per group | 19.26 | 11.63 | 17.94 | 23.42 | 13.73 | **17.19** | 46.43 |
| 4 Without Kiel Week | 20.70 | 11.85 | 18.27 | 23.28 | 13.67 | **17.55** | 46.40 |
| 7 Published inflation | 19.62 | 12.84 | 18.20 | 23.03 | 14.13 | **17.57** | 47.43 |
| **10 A Frozen trend (team's forecast and linear model, 2026-12-22)** | 18.53 | 11.89 | 17.51 | 23.53 | 13.62 | **17.01** | 46.68 |
| 10 B Price level | 19.87 | 11.59 | 18.38 | 23.48 | 13.92 | **17.45** | 46.50 |
| 10 C Recent level | 17.70 | 11.98 | 17.89 | 23.51 | 13.76 | **16.97** | 53.30 |
| 11 Neural network (average of seeds 0, 1, 2) | 18.33 | 11.25 | 17.44 | 22.40 | 14.33 | **16.75** | 53.80 |
| 12 Base network for tuning (average of seeds 0, 1, 2) | 20.73 | 11.47 | 19.01 | 24.64 | 15.11 | **18.19** | 59.11 |

**Kaggle public scores:** card 1 0.19990, card 3 0.23969 (both 2026-12-13; part of the test year only). Card 3 is worse despite better validation: level bias from card 2's trend, see LOG 2026-12-15. Card 10 A (trend frozen) 0.21108 (2026-12-22): the best model so far, but still behind card 1. All scores: [experiments/LOG.md](experiments/LOG.md), table of 2026-12-19.

**Team's forecast (2026-12-22, DECISIONS.md): card 10 A** ([3_Model/card10_level_fix.ipynb](3_Model/card10_level_fix.ipynb)), validation MAPE groups 1–5 together 17.01 % (bread 18.5 %, rolls 11.9 %, croissants 17.5 %, confectionery 23.5 %, cakes 13.6 %; seasonal bread 46.7 %), replacing card 1 by the adoption rule (4.0 points lower). Kaggle gap: card 1 is still better on the public leaderboard (0.19990 vs 0.21108), most likely because the Kaggle files are fitted on the training years only and A's frozen 2017 level is about 5 % too low for a test year in which sales seem to have risen.

**Reference (card 1):** seasonal baseline ([2_BaselineModel/seasonal_baseline.ipynb](2_BaselineModel/seasonal_baseline.ipynb)), validation MAPE bread 19.9 %, rolls 18.9 %, croissants 21.0 %, confectionery 25.7 %, cakes 19.7 % (groups 1–5 together 21.0 %); seasonal bread 54.3 % (reported separately). Bias: rolls +10.6 %, cakes +7.9 % too high (each in 11 of 12 months); bread −3.8 %.

The decision-rule thresholds in cards 2–9 come from the analysis plan, where they are marked as an agent proposal. On 2026-12-08 Annika added a minimum gain: an improvement counts only if it is at least 0.5 MAPE points (card 6 excluded: never adopted). *The team confirms the thresholds before card 2 is evaluated on the validation year.* Cards reviewed with `/to-experiments` on 2026-12-08: all nine kept; only card 1 is run for now; no neural-network card yet; how to handle the baseline's level bias stays a team question (open questions).

**Review lab (week 5):** [2_BaselineModel/review_lab_first_forecast.ipynb](2_BaselineModel/review_lab_first_forecast.ipynb).
- Annika's review found 7 problems, with one check each. After fixing them, the model is still worse than the seasonal baseline in every group (33.0 % vs 22.0 %).
- The agent review (`/review-results` in a separate session, without the project files) found the same 7 plus 5 more: negative forecasts, a weak holiday flag, Kiel Week unused, fragile MAPE, no uncertainty. Its baseline lacked the month, so it judged the model too kindly. Comparison and checks 8–9 are in Part D.
- Both reviews conclude: redo.

### 10. Findings 🤖
<!-- What we learned, how sure we are, and what the data cannot tell. -->
- **A neural network does not clearly beat the linear calendar model on the same inputs** (card 11, accepted 2026-12-19). Average validation error 16.75 % (three seeds) vs 17.01 % for card 10 A and 21.03 % for card 1; the 0.26-point difference lies within chance (bootstrap 95 % interval −0.68 to +0.15 points). Hints: confectionery better (22.40 vs 23.53 %), cakes and seasonal bread worse. *How sure:* one validation year; stopping epoch chosen on it (≈ 0.1 points optimistic). *What the data cannot tell:* whether the network would gain with other inputs or tuning (tuning cards need a compute budget).
- **Freezing the linear model's trend at the end of training removes most of its level bias a year ahead** (card 10, accepted 2026-12-22). On validation the gain is small (A 17.01 % vs card 3 17.19 %, bootstrap 95 % interval −0.32 to −0.03 points, below the 0.5-point minimum, so the forecast verdict is "rejected"), but on Kaggle A scores 0.21108 vs card 3 0.23969. The gain is almost all bread; rolls are slightly worse. The published price index does not fix the level (it takes over the falling trend). *How sure:* one validation year, one public Kaggle score; the choice of A was made after the results. *What the data cannot tell:* whether sales stay flat after 2018: A is a bet on that, and while sales were falling (backtest from 2015) the trend was better. A still forecasts about 5 % below the 2017/18 level, and card 1 is still better on Kaggle (0.19990).

### 11. Recommendation 👤
<!-- What the decision-maker should do, under which conditions. Signed off by the team. -->
*Signed off by the team on 13 December 2026 and discussed the same day in the course's Element chat (a screenshot shows it was finished on 13 December 2026); committed on 22 December 2026. Same text as the README section "For the operations manager"; numbers as of 13 December 2026.*

Sales go mostly with the weekday and the season, differently for each product (bread is lowest on Sundays, rolls highest), and also with public holidays, the day before a holiday and Kiel Week. Our best model misses a day's sales by 17.2 % on average, against 21.0 % for "the usual for this weekday and month" (about a fifth less error) and a linear model with the calendar alone reaches 17.5 %. The data cannot tell why sales move or foresee unplanned closures, it rests on one test year with only three open holidays and one Kiel Week, and the model still expects a decline that has stopped.

- Validation MAPE, groups 1–5 together (as of 13 December 2026): card 1 21.0 %, linear model (card 2) 17.5 %, best card (card 3) 17.2 %.
- **Update pending:** since 22 December 2026 the team's forecast is card 10 A (17.01 %, linear model and best card; DECISIONS.md 2026-12-22). The second sentence's numbers, the last clause about the expected decline, and a sentence on the Kaggle gap are to be updated together with the README.

---

## Open questions
<!-- Parking lot. Each item names who resolves it. -->
- **Kaggle submission vs. monthly setting:** the Kaggle test year has no sales, so sales-based features cannot be computed there. Submit a model without sales features, or skip such features for Kaggle? *Team decides before modelling.*
- **Which Kaggle score counts as the test result?** The test year is used once (DECISIONS.md, 2026-11-17). Is the card 1 baseline submission only a reference on the leaderboard, and the final model's submission the project's test result? Each score goes into `experiments/LOG.md`. *Team decides before the first upload.*
- **No weather vs. typical weather** for the main result: *team decides from validation results (both allowed, no observed weather).*
- **Source for holidays and school holidays (Schleswig-Holstein):** *team picks a source; agent adds it to AGENTS.md and the README.*
- **Safety margin** for sold-out vs. leftovers: possible extension; needs cost information from the manager. *Team.*
- **Validation year has one Kiel Week and one seasonal-bread season:** results for these are single cases. *Report as limit.*
- **Does the seasonal baseline carry an old level?** It averages all four training years, and the level fell in 2015/16. Card 1 measured the bias on the validation year: rolls +10.6 % and cakes +7.9 % too high (each in 11 of 12 months), bread −3.8 %. The options are:
  - keep the baseline as defined in block 4, and see whether card 2's year trend corrects the bias;
  - add a second reference built on the most recent training year;
  - change the baseline definition.
  *Team decides (block 4) before card 2 is judged.* Sources: [annika-time-series.ipynb](1_DatasetCharacteristics/annika-time-series.ipynb) chapter 8, [seasonal_baseline.ipynb](2_BaselineModel/seasonal_baseline.ipynb).
  - **Warning for cards built on card 2 (5, 6, 7, 9):** its trend (−4.4 %/year) pulls the Kaggle-year forecast too low; card 3 scored 0.23969 vs card 1's 0.19990 (LOG 2026-12-15). Before uploading, compare the file's average per opening day (groups 1–5) with ≈ 1,001 (2017/18). Options: trend frozen at end of training (validation 17.01 %), no trend, or a recent-level reference. *Team decides.*

## Decision log
See `DECISIONS.md`.
