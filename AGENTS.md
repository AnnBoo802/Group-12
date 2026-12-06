# Project constitution

This file tells coding agents (Claude Code, Codex, Cursor, …) what this project is about and which rules apply. It is read at the start of every agent session. The course infrastructure below is filled in. Your team adds the rest in week 3: `/setup-ds-project` adds a section that points to your canvas, glossary and decision log, and `/grill-question` fills the canvas.

## Team

Group 12: Syed Aqib Ali Zaidi (aqibzaidi35), Prashant Kalathoki (kalathokiprashant30-dotcom), Annika Boock (AnnBoo802), Thomas (ThomasWy9). Responsibilities: [to be decided, e.g. data preparation, baseline model, neural network, presentation].

## Data

- Sales, weather and Kiel Week data: see the [dataset documentation](https://github.com/opencampus-sh/intro-to-data-science-and-ml/blob/main/data/bakery/README.md). Load the files from `https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/`.
- Additional data sources:
  - **Consumer price index Germany** (Destatis, GENESIS table 61111-0002), via the open Bundesbank time-series API, series [`BBDP1.M.DE.N.VPI.C.A00000.I20.A`](https://api.statistiken.bundesbank.de/rest/data/BBDP1/M.DE.N.VPI.C.A00000.I20.A?startPeriod=2012-01&endPeriod=2019-12&lang=en) (overall index, unadjusted, 2020 = 100), 2012-01 – 2019-12. License: Datenlizenz Deutschland – Namensnennung 2.0. Built by `0_DataPreparation/inflation_destatis.ipynb` into `data/external/cpi_germany_monthly.csv` (`month`, `cpi_2020_100`) and `data/external/inflation_germany_quarterly.csv` (`quarter`, `cpi_2020_100`, `inflation_yoy_pct`, `available_from`).

## Conventions

- Environment: managed with **uv**. Install with `uv sync`; add packages only with `uv add <package>` (never `pip install`), and commit `pyproject.toml` and `uv.lock`.
- Work in Jupyter notebooks in the folder of the respective project step (`0_DataPreparation`, `1_DatasetCharacteristics`, `2_BaselineModel`, `3_Model`). Notebooks must run from top to bottom without errors.
- Every notebook starts with a short markdown cell explaining its purpose; important steps are explained in plain language.
- Weekdays are ordered Monday to Sunday, never alphabetically.
- Shared pipeline code (split dates, M−1 rule, seasonal baseline, metrics) lives in `bakery/`; notebooks import it with `sys.path.insert(0, "..")`, and `checks/` tests it. Change split dates or the baseline only there.
- [Further team conventions, e.g. naming of files and variables]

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
