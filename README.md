# Sales Forecasting for a Bakery Branch

## Description

This project focuses on sales forecasting for a bakery branch, utilizing historical sales data spanning from July 1, 2013, to July 31, 2018, to inform inventory and staffing decisions. We aim to predict future sales for six specific product categories: Bread, Rolls, Croissants, Confectionery, Cakes, and Seasonal Bread. Our methodology integrates statistical and machine learning techniques, beginning with a baseline linear regression model to identify fundamental trends, and progressing to a sophisticated neural network designed to discern more nuanced patterns and enhance forecast precision. The initiative encompasses data preparation, crafting bar charts with confidence intervals for visualization, and fine-tuning models to assess their performance on test data from August 1, 2018, to July 31, 2019, using the Mean Absolute Percentage Error (MAPE) metric for each product category.

### Task Type

Regression

### Results Summary

-   **Best Model:** [Name of the best-performing model]
-   **Evaluation Metric:** MAPE
-   **Result by Category** (Identifier):
    -   **Bread** (1): [XX]%
    -   **Rolls** (2): [XX]%
    -   **Croissant** (3): [XX]%
    -   **Confectionery** (4): [XX]%
    -   **Cake** (5): [XX]%
    -   **Seasonal Bread** (6): [XX]%

## For the operations manager

*Written and reviewed by the team on 13 December 2026 and discussed the same day in the course's Element chat; a screenshot of that chat shows it was finished on 13 December 2026. Committed to the repository on 22 December 2026. The numbers are those of 13 December 2026; an update is pending (see below).*

Sales go mostly with the weekday and the season, differently for each product (bread is lowest on Sundays, rolls highest), and also with public holidays, the day before a holiday and Kiel Week. Our best model misses a day's sales by 17.2 % on average, against 21.0 % for "the usual for this weekday and month" (about a fifth less error) and a linear model with the calendar alone reaches 17.5 %. The data cannot tell why sales move or foresee unplanned closures, it rests on one test year with only three open holidays and one Kiel Week, and the model still expects a decline that has stopped.

| Validation MAPE, product groups 1–5 together (2017-08-01 – 2018-07-31), as of 13 December 2026 | MAPE |
|---|---:|
| Card 1: seasonal baseline, "the usual for this weekday and month" | 21.0 % |
| Linear model: card 2, calendar regression | 17.5 % |
| Best card: card 3, open-holiday flag per product group | 17.2 % |

**Update pending (since 22 December 2026):** the team's forecast is now card 10 A (card 3 with its trend frozen at the end of training; validation 17.01 %), which is both the linear model and the best card ([DECISIONS.md](DECISIONS.md), 2026-12-22). When the three sentences are updated: the numbers in the second sentence change, the last clause ("still expects a decline that has stopped") no longer holds, because card 10 A no longer continues the decline, and the Kaggle gap and its likely cause are to be stated (card 1 still scores better on the public leaderboard, 0.19990 vs 0.21108).

## Documentation

1.  [**Data Import and Preparation**](0_DataPreparation/)
2.  [**Dataset Characteristics (Barcharts)**](1_DatasetCharacteristics/)
3.  [**Baseline Model**](2_BaselineModel/)
4.  [**Model Definition and Evaluation**](3_Model/)
5.  [**Presentation**](4_Presentation/README.md)

## Data

The sales, weather and Kiel Week data are documented in the [course resources repository](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md). Load them directly from there, e.g.:

```python
import pandas as pd

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
sales = pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv")
```

### Additional data sources

The Kaggle competition rules require every additional public data source to be named here (see [docs/kaggle-rules.md](docs/kaggle-rules.md)).

| Source | What we use it for | Variables created |
|---|---|---|
| **Consumer price index Germany** (Destatis, GENESIS table 61111-0002; via the open [Bundesbank time-series API](https://api.statistiken.bundesbank.de/rest/data/BBDP1/M.DE.N.VPI.C.A00000.I20.A?startPeriod=2012-01&endPeriod=2019-12&lang=en), series `BBDP1.M.DE.N.VPI.C.A00000.I20.A`, 2020 = 100). Licence: Datenlizenz Deutschland – Namensnennung 2.0 | Quarterly inflation (card 7) | `data/external/cpi_germany_monthly.csv` (`month`, `cpi_2020_100`) and `data/external/inflation_germany_quarterly.csv` (`quarter`, `cpi_2020_100`, `inflation_yoy_pct`, `available_from`), built by `0_DataPreparation/inflation_destatis.ipynb` |
| **Public holidays Schleswig-Holstein**: not downloaded. Computed from the fixed holiday dates and the date of Easter (`dateutil.easter`); Reformation Day (31 Oct) in 2017 and from 2018 on | Holiday flags (cards 2 and 3) | `holiday_open`, `day_before_holiday`, `day_after_holiday`; card 3: `holiday_open_g1` … `holiday_open_g5` instead of `holiday_open` (`bakery/calendar_regression.py`) |

## Setup

This repository uses [uv](https://docs.astral.sh/uv/). To reproduce the results, clone the repository and run `uv sync`; then select the Python interpreter from `.venv` as kernel for the notebooks. Add packages with `uv add <package>` so that `pyproject.toml` and `uv.lock` stay up to date for the whole team.

### Agent skills

The project uses the [agentic data science skills](https://github.com/steffen74/agentic-data-science) (`/setup-ds-project`, `/grill-question`, `/explore-data`, …).

- **Claude Code (CLI or VS Code extension):** nothing to install. When you open this folder for the first time, Claude Code asks whether you trust it: answer **yes**. The repository’s `.claude/settings.json` then loads the skills as a plugin and keeps them up to date with each new release. If the skills do not show up, check that VS Code is not in Restricted Mode and restart Claude Code.
- **GitHub Copilot, Codex, Cursor or another agent:** install the skills into this repository once with `npx skills@latest add steffen74/agentic-data-science` (needs [Node.js](https://nodejs.org/) 22.20 or newer) and commit them, so the whole team has them. If the installer asks which agents to install for, leave out Claude Code: it already gets the skills from the plugin. This makes a copy: run the command again when a new version is announced in the course room.


## Cover Image

[Replace `CoverImage/cover_image.png` with an image that represents your project.]

![Cover image](CoverImage/cover_image.png)
