# Analysis plan: bakery turnover forecast, one month ahead

*Label: `analysis-plan` · Group 12 · 2026-11-29 · Sources: CANVAS.md, DECISIONS.md, GLOSSARY.md*

## Decision and questions
Each month the operations manager of one branch in Kiel plans how much of each product group to bake on every opening day of the following month. On the planning day (1st of month M) we deliver a forecast of the **turnover** (Umsatz) per product group (Warengruppe) for every opening day of month M+1; the manager converts it into baking quantities. Main question: what turnover will each product group reach on a given opening day, as known on the planning day?

## Hypotheses
Written before any model is evaluated on the validation year. The exploratory tests H1–H7 in canvas block 2 were run on the training years only and motivate these hypotheses; they do not count as evidence on validation data.

1. **Calendar model beats the seasonal baseline.** A linear regression with weekday × product group, month, year trend, public-holiday flags and Kiel Week has a lower MAPE than the seasonal baseline.
   - *Test:* MAPE per product group on the validation year. *Expected:* lower in every group 1–5.
   - *Decision rule:* adopt as main model if MAPE is lower in **each** of groups 1–5; otherwise keep the seasonal baseline and report why.
2. **Holiday flags help on the days around holidays.** Flags for an open holiday, the day before and the day after a public holiday (Schleswig-Holstein).
   - *Test:* calendar model with vs without the flags; MAPE on holiday-related validation days and overall. *Expected:* lower on holiday-related days (training: day before about +25 %, day after about +12 %, open holiday like a Sunday).
   - *Decision rule:* keep if MAPE on holiday-related days is lower and overall MAPE is not higher.
3. **Kiel Week raises turnover.** Kiel Week flag, also × product group (training: about +15 %, croissants and rolls most).
   - *Test:* MAPE on the 9 Kiel Week days of the validation year, with vs without the flag. *Expected:* lower.
   - *Decision rule:* keep if not worse overall; report the Kiel Week result as a single case.
4. **Typical weather adds little.** Typical temperature or typical rain share per calendar week, from training years.
   - *Test:* calendar model with vs without. *Expected:* no clear gain (training: typical rain share added nothing).
   - *Decision rule:* keep only if overall MAPE is lower in at least 3 of groups 1–5; otherwise the main result uses no weather (resolves the open question "no weather vs typical weather").
5. **Observed rain × season is an upper limit, not a feature.** Rain flag × season (winter, spring, summer, autumn).
   - *Test:* calendar model plus observed rain × season, as a separate experiment. *Expected:* small gain, mainly in winter and for bread.
   - *Decision rule:* never adopted into the main forecast; reported as "if the weather were known exactly, the error would fall by …".
6. **Published inflation adds little.** Latest quarterly inflation published before the planning day.
   - *Test:* calendar model with vs without. *Expected:* no clear gain (training: hold-out MAPE 11.09 → 11.02 %).
   - *Decision rule:* keep only if MAPE is lower in at least 3 of groups 1–5 and not higher overall; otherwise drop.
7. **Rolls of month M−1 do not help the bread forecast.** Average rolls deviation from the usual level in month M−1 as a bread feature.
   - *Test:* bread MAPE with vs without. *Expected:* no gain (training: p = 0.77).
   - *Decision rule:* drop unless bread MAPE is lower.

## Target and unit
- **Target:** turnover (Umsatz) of one product group on one opening day.
- **Unit (row):** one product group × one opening day. Closed days, days without a confectionery row and seasonal bread outside its season are not forecast.
- **Moment:** the planning day, 1st of month M, for all opening days of month M+1 (lead time about 4–8 weeks).

## Data and known in advance
- **Sources:** course sales data (2013-07-01 – 2018-07-31), weather, Kiel Week; consumer price index Germany (Destatis, via the Bundesbank); public holidays Schleswig-Holstein computed from fixed dates and Easter.
- **All data is kept.** Missing values are not filled by the pipeline; the team analyses them by hand.
- **Join:** weather, Kiel Week and inflation are joined onto the sales with a left join on the date; every sales row stays.
- **Data decisions** (see DECISIONS.md): missing confectionery rows not filled; seasonal-bread season known in advance; closed days not forecast; extreme values kept; wind speed dropped; missing weather code as its own category; gaps in cloud cover left empty; product group and weekday as categories.
- **Known in advance (leakage boundary):** calendar, public and school holidays, Kiel Week dates, seasonal-bread season, closed public holidays; sales only up to the last day of month M−1; inflation only if published before the planning day.
- **Not known:** observed weather (stays in the data, but the main forecast does not rely on it; only in the upper-limit experiment), any value from month M+1, sales from month M, unplanned closures.

## Split and evaluation
- **Time-based split, no shuffling:** training 2013-07-01 – 2017-07-31 (7,493 rows, 1,462 days); validation year 2017-08-01 – 2018-07-31 (1,841 rows, 357 days).
- **Tuning and model choice** on the validation year only. Every learned step (scaling, seasonal baseline, typical weather, typical rain share) is fitted on training data only.
- **Test data** (Kaggle year 2018-08-01 – 2019-07-31) is used **once**, at the end, and the use is logged.

## Baseline and success
- **Baseline to beat:** seasonal baseline = average turnover per product group × weekday × month over the training years. Second reference: linear regression (course requirement).
- **Metrics:** MAPE per product group (main), MAE alongside. Too low and too high forecasts count equally.
- **Good enough:** lower MAPE than the seasonal baseline in each of product groups 1–5 on the validation year. Seasonal bread (6) reported separately.
- **Segments to report:** product group, weekday (Monday–Sunday), holidays, Kiel Week (one occurrence in the validation year: report as single case).

## Checkpoints
Confirmed by the team on 2026-11-29. Each check compares with an independent source of truth.

1. **Load** (course dataset README, Destatis/Bundesbank series)
   - Sales: 9,334 rows; columns id, Datum, Warengruppe, Umsatz; 2013-07-01 – 2018-07-31; id = YYMMDD + product group; no missing or non-positive turnover.
   - Weather 2,601 rows, one per date; Kiel Week 72 rows, 9 days per year; inflation 96 months and 32 quarters without gaps.
   - All rows are kept; missing values are reported, not filled.
2. **Merge** (key definition, left-join decision)
   - Left join keeps 9,334 rows; date × product group stays unique; Kiel Week flag only 0/1 with 45 Kiel Week dates.
   - Exactly 16 rows (3 dates) without weather.
   - Every row gets the latest inflation quarter published on or before its planning day.
3. **Features** (canvas block 6, calendar)
   - 36 public holidays in the training years; Reformation Day only in 2017 within the training years (permanent holiday in Schleswig-Holstein from 2018 on; matters for the test year, see card 2).
   - Product group and weekday one-hot: exactly one 1 per row; weekdays ordered Monday–Sunday.
   - Weather columns stay in the data, but the main feature set contains no observed weather.
   - Typical weather and typical rain share computed from training dates only.
   - Sales-based features only from sales up to the last day of month M−1.
   - No new missing values beyond the documented ones.
4. **Split** (split decision)
   - Training ends 2017-07-31 (7,493 rows); validation 2017-08-01 – 2018-07-31 (1,841 rows); disjoint.
   - Every learned step fitted on training data only.
5. **Predictions** (validation rows)
   - One prediction per validation row (1,841), no missing values, all above 0.
   - No prediction for closed days, days without a confectionery row, or seasonal bread outside its season.
6. **Metrics** (recorded known result)
   - MAPE and MAE computed on the validation year, per product group 1–5, seasonal bread separately.
   - Seasonal-baseline MAPE reproduces the value recorded when it was first computed.
   - The test year is evaluated once, and this is logged.

## Out of scope
- **Kaggle submission:** which model is submitted and the check of the submission against the Kaggle template are not part of this plan (the Kaggle year has no sales, so sales-based features cannot be computed there).
- Quantities in pieces, waste and costs of leftovers or sold-out days (not in the data); a safety margin for the manager.
- Other branches; forecasting closed days or unplanned closures.
- Day-ahead forecasting (e.g. rolls predicting bread on the next days).
- Neural network and its tuning: planned in a separate plan once the calendar model is evaluated.

## Open questions
- **Source for school holidays (Schleswig-Holstein):** team chooses a source before school holidays become a feature.
- **No weather vs typical weather** for the main result: decided by hypothesis 4 on the validation year (team).
- **Kaggle submission vs monthly setting:** team decides before the Kaggle submission (out of scope here).
- **Safety margin** for sold-out vs leftovers: needs cost information from the manager (team).
- **Neural network in this plan or a separate one:** postponed; team decides later (currently out of scope).
- **Decision-rule thresholds of hypotheses 1–7** (e.g. "lower MAPE in at least 3 of groups 1–5") are an agent proposal: team reviews them before any model is evaluated on the validation year.
- **Single cases in the validation year:** one Kiel Week and one seasonal-bread season, reported as limits.
