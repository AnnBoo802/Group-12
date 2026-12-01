# Analysis Plan: Monthly Bakery Sales Forecast

## Decision and questions

The operations manager decides each month how much to bake for every opening day of the following month. The analysis asks what Umsatz each Warengruppe should reach on a given opening day, using only information available on the Planning day.

## Hypotheses

1. **Rain lowers daily Umsatz.** Test the rain effect while holding weekday, month and year fixed, and report by Warengruppe. **Expected direction:** negative. **Decision rule:** keep rain only if observed-rain or allowed typical-rain tests improve validation MAPE beyond the baseline and the result is stable by segment; otherwise drop it.
2. **Kiel Week raises daily Umsatz.** Compare Kiel Week days with otherwise similar calendar periods. **Expected direction:** positive. **Decision rule:** keep a KielerWoche feature if it improves validation MAPE; otherwise drop it, while still reporting the result because only five Kiel Weeks exist.
3. **Turnover is higher in summer and lower in autumn and winter.** Test seasonal differences with weekday and year held fixed. **Expected direction:** summer higher than autumn and winter. **Decision rule:** keep calendar month or season if validation MAPE improves and the pattern is stable across product groups; otherwise use the simpler weekday and month baseline structure.
4. **The relationship between rolls and bread can improve bread forecasts.** Test shared movement and lagged relationships without using same-day sales. **Expected direction:** limited predictive gain for bread. **Decision rule:** add sales-based bread-versus-rolls features only if validation MAPE improves outside the limitation period and data up to month M−1 is sufficient; otherwise drop them.
5. **Weekday patterns differ by Warengruppe and public holidays affect demand.** Test weekday and holiday effects. **Expected direction:** confectionery, rolls and croissants higher on weekends; bread differs around holidays and Mondays. **Decision rule:** keep weekday-by-product and public-holiday features if they improve validation MAPE and remain interpretable; reject a feature for sparse segments without enough evidence.
6. **Rain has stronger effects in some seasons.** Test rain by season and compare with a typical-rain version. **Expected direction:** effects differ by season, especially more negative in winter. **Decision rule:** use only a typical rain share in the main model; observed rain remains an upper-limit experiment. Do not promote it to the main result without validation gain and a known-in-advance rule.
7. **Quarterly inflation explains part of turnover.** Test inflation from the latest quarter published by the Planning day. **Expected direction:** positive but overlapping with the time trend. **Decision rule:** keep inflation only if it improves validation MAPE or materially improves segment error, is published by the Planning day, and is not made less stable by overlap with the time trend.

## Target and unit

The target is Umsatz for one Warengruppe on one Opening day. Closed days have no target row. The manager plans all opening days of month M+1 on the first day of month M.

## Data and known in advance

Sales, weather and Kiel Week are the source data. Sales are left-joined to calendar sources by Datum, keeping every sales row. Calendar facts, including weekday, month, public holidays and KielerWoche, are known in advance. Sales features may use data only up to the last day of month M−1 for a forecast in month M+1.

Observed weather is not used in the main result. Inflation may use only a quarter whose publication date is on or before the Planning day. Missing Confectionery rows and Closed days are not filled or forecast.

## Split and evaluation

Training covers 2013-07-01 through 2017-07-31. Validation covers 2017-08-01 through 2018-07-31. The Kaggle test year is held out and touched once at the end. Transformations and baselines are fitted on Training data only. The Validation data is used for model selection and remains completely separate from the Training data.

## Baseline and success

The Seasonal baseline forecasts the average Umsatz for each Warengruppe, weekday and month from the Training years. MAPE is the main metric, reported per Warengruppe, and MAE is reported alongside. The success threshold is lower MAPE than the Seasonal baseline for each of Warengruppe 1–5 on Validation data. Warengruppe 6 is reported separately. Results are segmented by weekday, public holidays and Kiel Week, with sparse-segment limits stated plainly.

Error direction is symmetric because the cost of sold-out demand and leftovers is unknown. A safety margin is not planned until the operations manager provides cost or service-level information.

## Checkpoints

1. **Load:** compare sales shape, column names, keys, product groups, date range, and turnover bounds with the raw sales file. Independent sources are the raw file and the documented 9,334 sales rows.
2. **Merge:** verify the left join keeps every sales row, has one row per Datum and Warengruppe, sets KielerWoche to 0 or 1, and yields 45 Kiel Week dates. Independent sources are the sales keys and the Kiel Week source.
3. **Features:** verify missing values and feature ranges; verify calendar features are available before the Planning day; verify observed sales cannot enter a feature after month M−1. Independent sources are calendar facts, the feature publication rules, and source data keyed to a historical date.
4. **Split:** verify Training ends on 2017-07-31, Validation begins on 2017-08-01, intervals do not overlap, and dates do not cross boundaries. Independent sources are the split definition and the calendar.
5. **Predictions:** verify prediction IDs match the required test or submission IDs, have no missing values, no duplicate or extra rows, and remain in a plausible turnover range. Independent sources are the submission or test template and turnover domain bounds.
6. **Metrics:** verify MAPE and MAE use the intended Validation rows and the Training-only Seasonal baseline. Independent sources are held-out actuals and the baseline definition.

Existing raw-data and join tests implement part of this plan; remaining split, feature-boundary, prediction and metric checks must be added before the corresponding result is trusted.

## Out of scope

- Piece counts or baking quantities
- Forecasting Closed days
- Filling missing Confectionery turnover with zero or estimates
- Explaining sold-out demand above baked quantities
- Unplanned closures and unknown confectionery row gaps
- Cost-based asymmetric loss without manager cost information
- Causal claims from observational weather or inflation effects

## Open questions

- **Kaggle versus monthly planning:** the team decides whether sales-based features are omitted from the Kaggle submission or whether a submission model is restricted to information already available without future sales.
- **Main weather representation:** the team decides, from Validation results, whether the main model uses no weather or typical training-year rain values.
- **School holidays:** the team chooses the Schleswig-Holstein source for a future holiday feature.
- **Safety margin:** the operations manager must provide sold-out and leftover cost or service-level information before asymmetric targets or margins can be set.
- **Sparse events:** results for holidays, Kiel Week and seasonal bread should be reported with small-sample limits rather than treated as stable population effects.
