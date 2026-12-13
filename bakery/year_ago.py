"""Card 9: year-ago input (issues/09-year-ago-level.md; version chosen by Annika on 2026-12-13).

For a day in month M of year Y and product group g: the average turnover of group g over the opening days
of month M in year Y−1 ("same month last year"), computed by calendar month, not by shifting rows.
It is the only sales-based input of the model, so it must obey the M−1 rule (CANVAS block 6): month M of
Y−1 ends 11 months before month M of Y, long before the last known sales day.

Missing (first training year, or the group had no opening day in that month a year earlier): the input is
set to 0 and `year_ago_missing` = 1, so every row is kept (Annika's choice, 2026-12-13).
"""

import numpy as np
import pandas as pd


def monthly_means(sales: pd.DataFrame) -> pd.Series:
    """Average turnover per (product group, calendar month) over the opening days in `sales`."""
    return sales.groupby(["Warengruppe", sales["Datum"].dt.to_period("M")])["Umsatz"].mean()


def source_month(rows: pd.DataFrame) -> pd.Series:
    """The calendar month the year-ago input of each row comes from: the same month one year earlier."""
    return rows["Datum"].dt.to_period("M") - 12


def source_last_day(rows: pd.DataFrame) -> pd.Series:
    """Latest sales date the input of each row uses: the last day of its source month (for check 8)."""
    return source_month(rows).dt.end_time.dt.normalize()


def same_month_last_year(rows: pd.DataFrame, sales: pd.DataFrame) -> pd.DataFrame:
    """Inputs for `rows`: log of last year's same-month average (0 if missing) and a missing flag.
    `sales` are the sales known so far; only the source months are read from them."""
    means = monthly_means(sales)
    keys = pd.MultiIndex.from_arrays([rows["Warengruppe"], source_month(rows)])
    value = pd.Series(means.reindex(keys).to_numpy(), index=rows.index)
    missing = value.isna()
    return pd.DataFrame({"log_year_ago": np.log(value.where(~missing, 1.0)),
                         "year_ago_missing": missing.astype(int)}, index=rows.index)
