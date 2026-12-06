"""Raw data, split dates and weekday order (DECISIONS.md, 2026-11-17 and 2026-11-22).

The raw data is read-only: it is loaded from the course repository and never changed.
"""

import pandas as pd

BASE_URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"

# Time-based split (DECISIONS.md, 2026-11-17). The test year is the Kaggle year, used once at the end.
TRAIN_START = pd.Timestamp("2013-07-01")
TRAIN_END = pd.Timestamp("2017-07-31")
VAL_START = pd.Timestamp("2017-08-01")
VAL_END = pd.Timestamp("2018-07-31")

GROUPS = {1: "Bread", 2: "Rolls", 3: "Croissants", 4: "Confectionery", 5: "Cakes", 6: "Seasonal bread"}
MAIN_GROUPS = [1, 2, 3, 4, 5]          # success criterion; seasonal bread (6) is reported separately
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load_sales() -> pd.DataFrame:
    """Sales: one row per product group and opening day."""
    return pd.read_csv(BASE_URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])


def split(df: pd.DataFrame, date_col: str = "Datum") -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split by date into training and validation rows. Rows outside both periods are left out."""
    train = df[df[date_col].between(TRAIN_START, TRAIN_END)]
    val = df[df[date_col].between(VAL_START, VAL_END)]
    return train, val


def weekday_name(dates: pd.Series) -> pd.Categorical:
    """Weekday as an ordered category Monday → Sunday, so tables and charts never sort alphabetically."""
    return pd.Categorical(dates.dt.dayofweek.map(dict(enumerate(WEEKDAYS))), categories=WEEKDAYS, ordered=True)
