"""Checks on the split and the known-in-advance rule (canvas block 8, checks 7 and 8).

Sources of truth: the split decision (DECISIONS.md, 2026-11-17), the row counts in the analysis plan,
and dates counted by hand on a calendar.
"""

import pandas as pd
import pytest

from bakery import data, planning


# Check 7: training ends 2017-07-31, validation is 2017-08-01 – 2018-07-31, no overlap, nothing lost
def test_split_boundaries_and_row_counts(sales):
    train, val = data.split(sales)
    assert train["Datum"].min() == pd.Timestamp("2013-07-01")
    assert train["Datum"].max() == pd.Timestamp("2017-07-31")
    assert val["Datum"].min() == pd.Timestamp("2017-08-01")
    assert val["Datum"].max() == pd.Timestamp("2018-07-31")
    assert len(train) == 7493 and train["Datum"].nunique() == 1462      # analysis plan, "Split and evaluation"
    assert len(val) == 1841 and val["Datum"].nunique() == 357
    assert len(train) + len(val) == len(sales)                         # every row in exactly one part
    assert not set(train.index) & set(val.index)
    assert not set(train["Datum"]) & set(val["Datum"])


# Check 8: sales-based features for a day in month M+1 use sales up to the last day of month M−1 only
@pytest.mark.parametrize("day, last_known, lag", [
    ("2017-03-01", "2017-01-31", 29),     # February 2017 has 28 days
    ("2016-03-01", "2016-01-31", 30),     # leap year: February 2016 has 29 days
    ("2017-03-31", "2017-01-31", 59),
    ("2016-08-31", "2016-06-30", 62),
    ("2018-01-15", "2017-11-30", 46),     # across the turn of the year
])
def test_last_known_sales_day_hand_counted(day, last_known, lag):
    assert planning.last_known_sales_day(pd.Timestamp(day)) == pd.Timestamp(last_known)
    assert planning.smallest_allowed_lag(pd.Timestamp(day)) == lag


def test_smallest_allowed_lag_range():
    days = pd.date_range("2013-07-01", "2019-07-31")
    lags = pd.Series([planning.smallest_allowed_lag(d) for d in days], index=days)
    assert lags.min() == 29 and lags.max() == 62
    peak = lags[lags == 62].index
    assert set(zip(peak.month, peak.day)) == {(1, 31), (8, 31)}


def test_guard_rejects_lag_7_and_accepts_lag_364():
    targets = pd.Series(pd.date_range("2017-08-01", "2018-07-31"))
    with pytest.raises(AssertionError, match="only sales up to"):
        planning.assert_known_on_planning_day(targets, targets - pd.Timedelta(days=7))
    planning.assert_known_on_planning_day(targets, targets - pd.Timedelta(days=364))
