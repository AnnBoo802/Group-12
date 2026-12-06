"""Error measures (CANVAS block 4): MAPE per product group is the main metric, MAE alongside.
Too low and too high forecasts count equally. Bias shows the direction: positive = forecast too high.
"""

import pandas as pd

from bakery.data import GROUPS, weekday_name


def mape(actual: pd.Series, pred: pd.Series) -> float:
    """Mean absolute percentage error in %: average of |actual − forecast| / actual."""
    return float(((actual - pred).abs() / actual).mean() * 100)


def mae(actual: pd.Series, pred: pd.Series) -> float:
    """Mean absolute error, in the unit of the turnover."""
    return float((actual - pred).abs().mean())


def bias_pct(actual: pd.Series, pred: pd.Series) -> float:
    """Average over-forecast in % of the actual total: positive = too high, negative = too low."""
    return float((pred.sum() / actual.sum() - 1) * 100)


def _summary(g: pd.DataFrame) -> pd.Series:
    return pd.Series({"rows": len(g), "MAPE %": mape(g["Umsatz"], g["prediction"]),
                      "MAE": mae(g["Umsatz"], g["prediction"]), "bias %": bias_pct(g["Umsatz"], g["prediction"])})


def by_group(df: pd.DataFrame) -> pd.DataFrame:
    """One row per product group (1–6, in this order) with rows (= opening days), MAPE, MAE and bias."""
    out = df.groupby("Warengruppe").apply(_summary, include_groups=False)
    out.index = [f"{g} {GROUPS[g]}" for g in out.index]
    return out


def by_weekday(df: pd.DataFrame) -> pd.DataFrame:
    """One row per weekday, always ordered Monday → Sunday (check 10)."""
    return df.assign(weekday=weekday_name(df["Datum"])).groupby("weekday", observed=False).apply(_summary, include_groups=False)
