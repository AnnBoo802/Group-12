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

Options for card 10 (issues/10-level-fix.md), the level fix. `trend` replaces input 3:
- "linear" (default): the year trend as in cards 2 and 3, unchanged;
- "frozen": the same fit, but for days after the last training day the trend stays at its last value;
- "cpi": log of the consumer price index of the latest quarter published before the planning day
  (data/external/inflation_germany_quarterly.csv, `available_from` ≤ 1st of month M for a day in M+1);
- "none": no trend input.
`recent_level=True` adds one level correction per product group: the average log error of the fit on
the last year of its own training rows. Off by default.

The model is fitted on the training years only; `fit` refuses any other row (as the baseline does).
Forecasts are exp(log forecast), so they are always above 0.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from dateutil.easter import easter

from bakery.data import BASE_URL, TRAIN_END, TRAIN_START

TREND_ORIGIN = TRAIN_START
HOLIDAY_FLAGS = ["holiday_open", "day_before_holiday", "day_after_holiday"]
TRENDS = ("linear", "frozen", "cpi", "none")
CPI_FILE = Path(__file__).resolve().parents[1] / "data" / "external" / "inflation_germany_quarterly.csv"


def planning_day(dates: pd.Series) -> pd.Series:
    """Planning day of each forecast day (CANVAS block 6): a day in month M+1 is planned on the 1st of month M."""
    return (dates.dt.to_period("M") - 1).dt.to_timestamp()


def load_cpi_quarters() -> pd.DataFrame:
    """Quarterly CPI (2020 = 100) with the day each quarter's value was published (`available_from`)."""
    cpi = pd.read_csv(CPI_FILE, parse_dates=["available_from"])
    return cpi[["quarter", "cpi_2020_100", "available_from"]].sort_values("available_from")


def published_cpi(dates: pd.Series, cpi: pd.DataFrame | None = None) -> pd.DataFrame:
    """For each date: the latest CPI quarter with `available_from` ≤ its planning day (no later information).
    Returns columns planning_day, quarter, cpi_2020_100, available_from with the index of `dates`."""
    cpi = load_cpi_quarters() if cpi is None else cpi
    left = pd.DataFrame({"planning_day": planning_day(dates).astype("datetime64[ns]"), "_row": np.arange(len(dates))})
    right = cpi.assign(available_from=cpi["available_from"].astype("datetime64[ns]"))
    out = pd.merge_asof(left.sort_values("planning_day"), right,
                        left_on="planning_day", right_on="available_from", direction="backward")
    out = out.sort_values("_row").drop(columns="_row")
    if out["cpi_2020_100"].isna().any():
        raise ValueError("no CPI quarter published before the planning day for some rows")
    return out.set_axis(dates.index)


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
                      open_holiday_by_group: bool = False, trend: str = "linear") -> pd.DataFrame:
    """All calendar inputs for `rows` (columns Datum, Warengruppe), before the reference columns are dropped.
    Uses only the date and the product group (and, for trend="cpi", the CPI published before the planning
    day): never turnover and never weather."""
    if trend not in TRENDS:
        raise ValueError(f"trend must be one of {TRENDS}, got {trend!r}")
    holidays = sh_holidays() if holidays is None else holidays
    d, g = rows["Datum"], rows["Warengruppe"]
    out = {}
    if trend in ("linear", "frozen"):
        out["trend_years"] = (d - TREND_ORIGIN).dt.days / 365.25
    elif trend == "cpi":
        out["log_cpi"] = np.log(published_cpi(d)["cpi_2020_100"])
    out |= {"holiday_open": d.isin(holidays).astype(int),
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
                 open_holiday_by_group: bool = False, trend: str = "linear", recent_level: bool = False):
        if trend not in TRENDS:
            raise ValueError(f"trend must be one of {TRENDS}, got {trend!r}")
        self.kiel_week = kiel_week
        self.holidays = sh_holidays() if holidays is None else holidays
        self.open_holiday_by_group = open_holiday_by_group
        self.trend = trend
        self.recent_level = recent_level

    def _features(self, rows: pd.DataFrame) -> pd.DataFrame:
        return calendar_features(rows, self.kiel_week, self.holidays, self.open_holiday_by_group, self.trend)

    def fit(self, train: pd.DataFrame) -> "CalendarRegression":
        outside = ~train["Datum"].between(TRAIN_START, TRAIN_END)
        if outside.any():
            raise ValueError(f"fit() got {outside.sum()} rows outside the training years: the model may use training data only.")
        self.last_training_day = train["Datum"].max()
        self.last_trend_years = (self.last_training_day - TREND_ORIGIN).days / 365.25
        X = self._features(train)
        seen = X.columns[X.any()]                                     # combinations that occur in training
        month_cols = [c for c in seen if c.startswith("m_")]
        reference = {min(c for c in month_cols if c.startswith(f"m_g{g}_")) for g in train["Warengruppe"].unique()}
        self.reference_months = sorted(reference)
        self.columns = [c for c in seen if c not in reference]
        A = X[self.columns].to_numpy(float)
        assert np.linalg.matrix_rank(A) == A.shape[1], "inputs are collinear"
        coef, *_ = np.linalg.lstsq(A, np.log(train["Umsatz"].to_numpy(float)), rcond=None)
        self.coef = pd.Series(coef, index=self.columns)
        self.level_offset = pd.Series(0.0, index=sorted(train["Warengruppe"].unique()))
        if self.recent_level:                       # card 10 C: average log error on the last training year
            recent = train[train["Datum"] > self.last_training_day - pd.DateOffset(years=1)]
            error = np.log(recent["Umsatz"]) - self.design(recent) @ self.coef
            self.recent_year = (recent["Datum"].min(), recent["Datum"].max())
            self.level_offset = error.groupby(recent["Warengruppe"]).mean().reindex(self.level_offset.index, fill_value=0.0)
        return self

    def design(self, rows: pd.DataFrame) -> pd.DataFrame:
        X = self._features(rows)
        unseen = [c for c in X if c.startswith(("wd_", "m_")) and c not in self.columns
                  and c not in self.reference_months and X[c].any()]
        if unseen:
            raise ValueError(f"combinations not seen in training: {unseen}")
        if self.trend == "frozen":                  # card 10 A: trend held at its value on the last training day
            X["trend_years"] = X["trend_years"].clip(upper=self.last_trend_years)
        return X[self.columns]

    def predict(self, rows: pd.DataFrame) -> pd.Series:
        """Forecast in turnover units (exp of the log forecast), same index as `rows`."""
        log_forecast = self.design(rows) @ self.coef
        if self.recent_level:
            log_forecast = log_forecast + rows["Warengruppe"].map(self.level_offset).fillna(0.0)
        return np.exp(log_forecast).rename("prediction")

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
