# Kaggle competition rules

Summary of the rules of the course competition [Bakery Sales Prediction Winter 2026/27](https://www.kaggle.com/competitions/bakery-sales-prediction-winter-2026-27), taken from its Overview, Data and Rules tabs (checked by Thomas, 2026-12-13). The competition page is the source; this file only collects what matters for our work. The team's choices that follow from these rules are in the [decision log](../DECISIONS.md).

---

## 1. Rules

| Rule | What it means for us |
|---|---|
| **Team limit:** at most **4 members**, as in the course project. | Our team has 4 members. (DECISIONS.md, 2026-12-06, said 5; corrected 2026-12-13.) |
| **Submission limit:** at most **5 submissions per day**. | Agree in the team who uploads which card. |
| **Data use:** the provided sales and weather data may be used **only for the course project**. | The Kaggle files stay in `data/kaggle/`, which is gitignored; they are never committed (DECISIONS.md, 2026-12-06). |
| **Extra data:** other publicly available data (for example public and school holidays or events) may be added. **Each source must be named in the README** of the repository. | Every external source goes into the "Data" section of [README.md](../README.md) when it is added. |

## 2. Task and evaluation

- **Task:** predict the daily turnover (`Umsatz`) of six product groups of one bakery branch in Kiel: 1 Bread, 2 Rolls, 3 Croissant, 4 Confectionery, 5 Cake, 6 Seasonal Bread.
- **Training data:** 2013-07-01 – 2018-07-31. **Test data:** the 12 months after that, without turnover.
- **Suggested baseline:** average turnover per product group × weekday × month. Every later model should beat it (our card 1).
- **Metric:** MAPE (mean absolute percentage error), lower is better:
  `MAPE = 100 % / n × Σ |actual − forecast| / |actual|`

## 3. Submission file

- One prediction for every `id` in `test.csv`, with a header row.
- **Column names:** the example on the Overview tab writes `id,umsatz` (lowercase). The downloaded `sample_submission.csv` uses **`id,Umsatz`**. Our card 1 file used `Umsatz` and Kaggle scored it, so we keep the format of `sample_submission.csv` (check 11, `checks/test_kaggle_submission.py`).

## 4. Files of the competition

`train.csv` (same as the course file `umsatzdaten_gekuerzt.csv`), `test.csv`, `sample_submission.csv`, `wetter.csv` (weather in Kiel, 2012-01-01 – 2019-08-01) and `kiwo.csv` (Kiel Week dates). Licence: subject to the competition rules.
