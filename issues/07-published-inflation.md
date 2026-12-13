# Card 7: Published inflation (plan hypothesis 6)

*Labels: `experiment`, `ready-for-agent` · Plan: [plan-bakery-forecast.md](plan-bakery-forecast.md), hypothesis 6 · Created 2026-12-06*

## Hypothesis
The latest quarterly inflation published before the planning day adds little. On the training years the hold-out MAPE went from 11.09 % to 11.02 %, and inflation overlaps with the time trend (CANVAS block 2, H7).

## Change
Calendar regression from card 2 **with vs without** published quarterly inflation, from `data/external/inflation_germany_quarterly.csv`, using the latest quarter with `available_from` ≤ planning day. Nothing else changes.

## Decision rule
Keep only if the validation MAPE for groups 1–5 together is at least 0.5 points lower (rule changed 2026-12-13: overall MAPE decides; the MAPE per group is reported, not required); otherwise drop.

*Minimum gain (Annika, 2026-12-08; team confirms): an improvement counts only if it is at least 0.5 MAPE points.*

## Checks
- **Stay green:** all earlier checks.
- **New:**
  - every row gets the latest quarter with `available_from` ≤ its planning day
  - no row uses the quarter that contains its own month
  - no missing inflation values after the join.

## Blocked by
Card 2.

## Run: 2026-12-13
**Notebook:** `3_Model/published-inflation.ipynb`
**Validation:** 2017-08-01–2018-07-31, 1,841 rows.
**Leakage rule:** for a target day in month M+1, the planning day was the first day of month M; only inflation quarters with `available_from <= planning_day` were eligible.
**Overall MAPE:**
- Seasonal baseline/Card 1: 21.030%
- Annika's Calendar/Card 2: 17.504%
- Published-inflation/Card 7: 17.566%
- Gain vs Card 2: −0.062 percentage points

**Verdict:** DROP/INCONCLUSIVE. Card 7 did not improve Card 2 overall MAPE by at least 0.5 points.

Per product group against Card 2:

| Group | Card 7 MAPE | Card 2 MAPE | Difference |
|---|---:|---:|---:|
| 1 Bread | 19.621% | 20.706% | -1.084 |
| 2 Rolls | 12.838% | 11.693% | +1.146 |
| 3 Croissants | 18.202% | 18.068% | +0.133 |
| 4 Confectionery | 23.035% | 23.335% | -0.300 |
| 5 Cakes | 14.132% | 13.717% | +0.416 |

Compared with Card 1, Card 7 improves all five product groups: bread 19.621 vs 19.914, rolls 12.838 vs 18.871, croissants 18.202 vs 21.030, confectionery 23.035 vs 25.655, cakes 14.132 vs 19.680.

**Outputs:** `3_Model/predictions/published_inflation_validation.csv`, `published_inflation_vs_card2.csv`, `published_inflation_vs_card1.csv`, `published_inflation_summary.csv`.
