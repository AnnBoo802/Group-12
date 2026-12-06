"""Seasonal baseline (CANVAS block 4; DECISIONS.md, 2026-11-17): the average turnover per
product group × weekday × month over the training years. It is the reference every model must beat.
"""

import pandas as pd

from bakery.data import TRAIN_END, TRAIN_START

KEYS = ["Warengruppe", "weekday", "month"]


def _keys(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({"Warengruppe": df["Warengruppe"].values,
                         "weekday": df["Datum"].dt.dayofweek.values,
                         "month": df["Datum"].dt.month.values}, index=df.index)


def fit(train: pd.DataFrame) -> pd.DataFrame:
    """Average turnover per product group × weekday × month. Refuses rows outside the training years (check 9)."""
    outside = ~train["Datum"].between(TRAIN_START, TRAIN_END)
    if outside.any():
        raise ValueError(f"fit() got {outside.sum()} rows outside the training years: the baseline may use training data only.")
    table = _keys(train).assign(Umsatz=train["Umsatz"]).groupby(KEYS)["Umsatz"].agg(baseline="mean", n_days="count")
    return table.reset_index()


def predict(table: pd.DataFrame, rows: pd.DataFrame) -> pd.Series:
    """Baseline value for each row (same index as `rows`). Missing combinations stay empty (NaN), never 0."""
    merged = _keys(rows).reset_index().merge(table, on=KEYS, how="left").set_index("index")
    return merged["baseline"].reindex(rows.index).rename("prediction")
