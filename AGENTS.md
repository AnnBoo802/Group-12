# Project constitution

This file tells coding agents (Claude Code, Codex, Cursor, …) what this project is about and which rules apply. It is read at the start of every agent session. The course infrastructure below is filled in. Your team adds the rest in week 3: `/setup-ds-project` adds a section that points to your canvas, glossary and decision log, and `/grill-question` fills the canvas.

## Team

Group 12: Syed Aqib Ali Zaidi (aqibzaidi35), Prashant Kalathoki (kalathokiprashant30-dotcom), Annika Boock (AnnBoo802), Thomas (ThomasWy9). Responsibilities: [to be decided, e.g. data preparation, baseline model, neural network, presentation].

## Data

- Sales, weather and Kiel Week data: see the [dataset documentation](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md). Load the files from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/`.
- Additional data sources:
  - **Consumer price index Germany** (Destatis, GENESIS table 61111-0002), via the open Bundesbank time-series API, series [`BBDP1.M.DE.N.VPI.C.A00000.I20.A`](https://api.statistiken.bundesbank.de/rest/data/BBDP1/M.DE.N.VPI.C.A00000.I20.A?startPeriod=2012-01&endPeriod=2019-12&lang=en) (overall index, unadjusted, 2020 = 100), 2012-01 – 2019-12. License: Datenlizenz Deutschland – Namensnennung 2.0. Built by `0_DataPreparation/inflation_destatis.ipynb` into `data/external/cpi_germany_monthly.csv` (`month`, `cpi_2020_100`) and `data/external/inflation_germany_quarterly.csv` (`quarter`, `cpi_2020_100`, `inflation_yoy_pct`, `available_from`).
- **Kaggle competition** ([Bakery Sales Prediction Winter 2026/27](https://www.kaggle.com/competitions/bakery-sales-prediction-winter-2026-27); full rules and our notes: [docs/kaggle-rules.md](docs/kaggle-rules.md)):
  - **Test period:** 2018-08-01 – 2019-07-30 (`test.csv`, 1,830 IDs, no turnover). It is the test year: used once at the end, never for choosing a model (DECISIONS.md 2026-11-17).
  - **Metric:** MAPE (mean absolute percentage error), lower is better.
  - **Submission format:** one prediction per ID of `test.csv`, columns `id,Umsatz` as in `sample_submission.csv`, with a header row (checked by `checks/test_kaggle_submission.py`).
  - **Product groups:** 1 Bread, 2 Rolls, 3 Croissant, 4 Confectionery, 5 Cake, 6 Seasonal Bread.
  - The competition files stay in `data/kaggle/` (gitignored) and are never committed (DECISIONS.md 2026-12-06).

## Conventions

- Environment: managed with **uv**. Install with `uv sync`; add packages only with `uv add <package>` (never `pip install`), and commit `pyproject.toml` and `uv.lock`.
- Work in Jupyter notebooks in the folder of the respective project step (`0_DataPreparation`, `1_DatasetCharacteristics`, `2_BaselineModel`, `3_Model`). Notebooks must run from top to bottom without errors.
- Every notebook starts with a short markdown cell explaining its purpose; important steps are explained in plain language.
- Weekdays are ordered Monday to Sunday, never alphabetically.
- Shared pipeline code (split dates, M−1 rule, seasonal baseline, metrics) lives in `bakery/`; notebooks import it with `sys.path.insert(0, "..")`, and `checks/` tests it. Change split dates or the baseline only there.
- **Names in new cards and submissions** (course weeks 6 and 7). Every card from card 13 on carries its owner's name, lowercase (`annika`, `aqib`, `prashant`, `thomas`):
  - card file `issues/NN-<name>-<change>.md`; its title line ends with `· <Name>`;
  - notebook `3_Model/<name>-<change>.ipynb`; tuning cards get their own folder `3_Model/card-NN-<name>-<lever>/`, copied from the base card's folder `3_Model/card-12-network-base/`;
  - Kaggle file `data/kaggle/submission_cardNN_<name>_<change>.csv`; the log entry names the owner in its heading, e.g. `## 2027-01-02: Card 13 Learning rate (Thomas)`.
  - Team cards carry no name in the file name; the title line or log heading says `(team)` (cards 1 and 2 are team cards; card 12 is the team's base for the tuning cards, built by Thomas).
  - Existing files (cards 1–12) keep their names, because renaming would break the links in the canvas, log and decisions.

## How the agent should work

- Explain what you do in plain language and name the concept behind it. Many team members are not programmers.
- State your plan before you change code, and point out what we should check in the results.
- Never invent results: run the code and report what it actually returns.
- Questions about the decision, the audiences, what counts as success, what is known in advance, how to split the data and which checks to run are the team’s to decide. If the canvas or the decision log does not settle them yet, ask; do not decide them yourself.
- Only work inside this repository. Ask before deleting files, installing software outside the project environment or pushing to GitHub.
- Never write passwords, API keys or personal data into files.

## Agentic data science

- Canvas: `CANVAS.md` (read before any analysis work; update when something is decided)
- Glossary: `GLOSSARY.md`; decisions: `DECISIONS.md`
- Checks: `checks/`, run with `uv run python -m pytest checks`; experiment log: `experiments/LOG.md`
- Tracker: GitHub Issues on `AnnBoo802/Group-12` with labels `analysis-plan`, `experiment`, `ready-for-agent`
- Data: `umsatzdaten_gekuerzt.csv`, `wetter.csv`, `kiwo.csv`, loaded from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/`. Raw data is read-only.
