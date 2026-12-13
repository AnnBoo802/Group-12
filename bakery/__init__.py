"""Shared building blocks for the bakery forecast (used by notebooks and by checks/).

- data:     loading the raw files, split dates, weekday order
- planning: the known-in-advance rule (sales only up to the last day of month M−1)
- baseline: the seasonal baseline (average per product group × weekday × month)
- metrics:  MAPE, MAE and bias, per product group and per weekday
- calendar_regression: card 2, linear regression on log(turnover) with calendar inputs and SH holidays

Import in a notebook one folder below the repository root with:
    import sys; sys.path.insert(0, "..")
    from bakery import data, planning, baseline, metrics
"""
