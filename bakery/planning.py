"""Known in advance (CANVAS block 6): on the planning day (1st of month M) the manager plans every
opening day of month M+1, using sales only up to the last day of month M−1.

Example: a forecast for any day in March is made on 1 February with sales up to 31 January.
"""

import pandas as pd


def last_known_sales_day(day: pd.Timestamp) -> pd.Timestamp:
    """Last sales day that may be used for a forecast of `day` (`day` lies in month M+1 → last day of M−1)."""
    first_of_month_m = (day - pd.DateOffset(months=1)).replace(day=1)
    return first_of_month_m - pd.Timedelta(days=1)


def smallest_allowed_lag(day: pd.Timestamp) -> int:
    """Smallest number of calendar days a sales value must lie back to be known for `day` (29 to 62)."""
    return (day - last_known_sales_day(day)).days


def assert_known_on_planning_day(target_dates: pd.Series, source_dates: pd.Series) -> None:
    """Check 8: for each row, the sales date a feature was computed from must be ≤ the last known sales day.

    `target_dates[i]` is the day being forecast, `source_dates[i]` the latest sales date the feature
    for that row used. Raises AssertionError with the first offending row.
    """
    target_dates = pd.to_datetime(pd.Series(target_dates)).reset_index(drop=True)
    source_dates = pd.to_datetime(pd.Series(source_dates)).reset_index(drop=True)
    limit = target_dates.map(last_known_sales_day)
    bad = source_dates > limit
    if bad.any():
        i = bad.idxmax()
        raise AssertionError(
            f"Feature for {target_dates[i]:%Y-%m-%d} uses sales from {source_dates[i]:%Y-%m-%d}, "
            f"but only sales up to {limit[i]:%Y-%m-%d} are known on the planning day ({bad.sum()} rows affected)."
        )
