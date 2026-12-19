"""Card 2: calendar regression (issues/02-calendar-regression.md; DECISIONS.md, 2026-12-13).

A linear regression (ordinary least squares) on log(turnover) with calendar inputs only, so every
input is known in advance and exists for every Kaggle test ID (CANVAS block 6):

1. weekday × product group (one-hot, Monday–Sunday)
2. month × product group (one-hot; each group's first training month is the reference)
3. one year trend for all groups: years since the start of training (2013-07-01)
4. holiday flags for Schleswig-Holstein: open holiday, day before a holiday, day after a holiday
   (by calendar day, not by row)
5. Kiel Week (0/1) × product group, from the course's kiwo.csv

Option for card 3 (issues/03-holiday-flags.md): `open_holiday_by_group=True` replaces the shared
flag `holiday_open` by one open-holiday flag per product group (`holiday_open_g1` … `_g6`). Off by default, so
card 2 is unchanged.

The model is fitted on the training years only; `fit` refuses any other row (as the baseline does).
Forecasts are exp(log forecast), so they are always above 0.
"""

import numpy as np
import pandas as pd
from dateutil.easter import easter

from bakery.data import BASE_URL, TRAIN_END, TRAIN_START

TREND_ORIGIN = TRAIN_START
HOLIDAY_FLAGS = ["holiday_open", "day_before_holiday", "day_after_holiday"]


def sh_holidays(first_year: int = 2012, last_year: int = 2020) -> pd.DatetimeIndex:
    """Public holidays in Schleswig-Holstein, from fixed dates and Easter.

    Fixed: New Year, 1 May, German Unity Day (3 Oct), Christmas (25 and 26 Dec).
    From Easter Sunday: Good Friday (−2), Easter Monday (+1), Ascension (+39), Whit Monday (+50).
    Reformation Day (31 Oct): 2017 (one-off, nationwide) and every year from 2018 (permanent in Schleswig-Holstein).
    """
    days = []
    for y in range(first_year, last_year + 1):
        e = pd.Timestamp(easter(y))
        days += [pd.Timestamp(y, 1, 1), pd.Timestamp(y, 5, 1), pd.Timestamp(y, 10, 3),
                 pd.Timestamp(y, 12, 25), pd.Timestamp(y, 12, 26)]
        days += [e + pd.Timedelta(days=k) for k in (-2, 1, 39, 50)]
        if y >= 2017:
            days.append(pd.Timestamp(y, 10, 31))
    return pd.DatetimeIndex(sorted(days))


def load_kiel_week() -> pd.DatetimeIndex:
    """Kiel Week days from the course's kiwo.csv (raw data, read-only)."""
    return pd.DatetimeIndex(pd.read_csv(BASE_URL + "kiwo.csv", parse_dates=["Datum"])["Datum"])


def calendar_features(rows: pd.DataFrame, kiel_week: pd.DatetimeIndex,
                      holidays: pd.DatetimeIndex | None = None,
                      open_holiday_by_group: bool = False) -> pd.DataFrame:
    """All calendar inputs for `rows` (columns Datum, Warengruppe), before the reference columns are dropped.
    Uses only the date and the product group: never turnover and never weather."""
    holidays = sh_holidays() if holidays is None else holidays
    d, g = rows["Datum"], rows["Warengruppe"]
    out = {"trend_years": (d - TREND_ORIGIN).dt.days / 365.25,
           "holiday_open": d.isin(holidays).astype(int),
           "day_before_holiday": (d + pd.Timedelta(days=1)).isin(holidays).astype(int),
           "day_after_holiday": (d - pd.Timedelta(days=1)).isin(holidays).astype(int)}
    if open_holiday_by_group:                                         # card 3: one open-holiday effect per group
        is_open = out.pop("holiday_open").astype(bool)
        for group in range(1, 7):
            out[f"holiday_open_g{group}"] = (is_open & (g == group)).astype(int)
    kw = d.isin(kiel_week)
    for group in range(1, 7):
        out[f"kiwo_g{group}"] = (kw & (g == group)).astype(int)
    for group in range(1, 7):
        for dow in range(7):
            out[f"wd_g{group}_{dow}"] = ((g == group) & (d.dt.dayofweek == dow)).astype(int)
    for group in range(1, 7):
        for month in range(1, 13):
            out[f"m_g{group}_{month:02d}"] = ((g == group) & (d.dt.month == month)).astype(int)
    return pd.DataFrame(out, index=rows.index)


class CalendarRegression:
    """OLS on log(turnover). No separate intercept: the weekday × group columns carry each group's level."""

    def __init__(self, kiel_week: pd.DatetimeIndex, holidays: pd.DatetimeIndex | None = None,
                 open_holiday_by_group: bool = False):
        self.kiel_week = kiel_week
        self.holidays = sh_holidays() if holidays is None else holidays
        self.open_holiday_by_group = open_holiday_by_group

    def fit(self, train: pd.DataFrame) -> "CalendarRegression":
        outside = ~train["Datum"].between(TRAIN_START, TRAIN_END)
        if outside.any():
            raise ValueError(f"fit() got {outside.sum()} rows outside the training years: the model may use training data only.")
        X = calendar_features(train, self.kiel_week, self.holidays, self.open_holiday_by_group)
        seen = X.columns[X.any()]                                     # combinations that occur in training
        month_cols = [c for c in seen if c.startswith("m_")]
        reference = {min(c for c in month_cols if c.startswith(f"m_g{g}_")) for g in train["Warengruppe"].unique()}
        self.reference_months = sorted(reference)
        self.columns = [c for c in seen if c not in reference]
        A = X[self.columns].to_numpy(float)
        assert np.linalg.matrix_rank(A) == A.shape[1], "inputs are collinear"
        coef, *_ = np.linalg.lstsq(A, np.log(train["Umsatz"].to_numpy(float)), rcond=None)
        self.coef = pd.Series(coef, index=self.columns)
        return self

    def design(self, rows: pd.DataFrame) -> pd.DataFrame:
        X = calendar_features(rows, self.kiel_week, self.holidays, self.open_holiday_by_group)
        unseen = [c for c in X if c.startswith(("wd_", "m_")) and c not in self.columns
                  and c not in self.reference_months and X[c].any()]
        if unseen:
            raise ValueError(f"combinations not seen in training: {unseen}")
        return X[self.columns]

    def predict(self, rows: pd.DataFrame) -> pd.Series:
        """Forecast in turnover units (exp of the log forecast), same index as `rows`."""
        return np.exp(self.design(rows) @ self.coef).rename("prediction")

    def effect_pct(self, column: str) -> float:
        """Effect of a 0/1 input in % of turnover, all else equal: (e^b − 1) × 100."""
        return float((np.exp(self.coef[column]) - 1) * 100)


class PublishedInflationRegression(CalendarRegression):
    """Card 7: Card 2 calendar inputs plus the latest published quarterly inflation."""

    def fit(self, train: pd.DataFrame) -> "PublishedInflationRegression":
        outside = ~train["Datum"].between(TRAIN_START, TRAIN_END)
        if outside.any():
            raise ValueError(f"fit() got {outside.sum()} rows outside the training years: the model may use training data only.")
        X = calendar_features(train, self.kiel_week, self.holidays)
        seen = X.columns[X.any()]
        month_cols = [c for c in seen if c.startswith("m_")]
        reference = {min(c for c in month_cols if c.startswith(f"m_g{g}_"))
                     for g in train["Warengruppe"].unique()}
        self.reference_months = sorted(reference)
        calendar_columns = [c for c in seen if c not in reference]
        A = np.column_stack([
            X[calendar_columns].to_numpy(float),
            train["published_inflation"].to_numpy(float),
        ])
        if np.linalg.matrix_rank(A) != A.shape[1]:
            raise ValueError("calendar and published-inflation inputs are collinear")
        coef, *_ = np.linalg.lstsq(A, np.log(train["Umsatz"].to_numpy(float)), rcond=None)
        self.columns = calendar_columns
        self.coef = pd.Series(
            np.r_[coef[:-1], coef[-1]],
            index=[*calendar_columns, "published_inflation"],
        )
        return self

    def design(self, rows: pd.DataFrame) -> pd.DataFrame:
        X = calendar_features(rows, self.kiel_week, self.holidays)
        X["published_inflation"] = rows["published_inflation"].astype(float)
        unseen = [c for c in X if c.startswith(("wd_", "m_")) and c not in self.columns
                  and c not in self.reference_months and X[c].any()]
        if unseen:
            raise ValueError(f"combinations not seen in training: {unseen}")
        return X[[*self.columns, "published_inflation"]]
