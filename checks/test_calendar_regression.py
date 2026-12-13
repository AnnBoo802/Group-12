"""Checks on card 2, the calendar regression (issues/02-calendar-regression.md, section "Checks").

The prediction files are written by 3_Model/card2_calendar_regression.ipynb. If a check here fails after
the notebook or bakery/calendar_regression.py was changed, the model is no longer the one in experiments/LOG.md.
The Kaggle checks are skipped on laptops without data/kaggle/ (competition rules, DECISIONS.md 2026-12-06).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from bakery import calendar_regression as cr
from bakery import data

ROOT = Path(__file__).resolve().parents[1]
PREDICTIONS = ROOT / "3_Model" / "predictions" / "card2_calendar_regression_validation.csv"
CARD1 = ROOT / "2_BaselineModel" / "predictions" / "seasonal_baseline_validation.csv"
KAGGLE = ROOT / "data" / "kaggle"
TEST, SAMPLE = KAGGLE / "test.csv", KAGGLE / "sample_submission.csv"
SUBMISSION = KAGGLE / "submission_card2_calendar_regression.csv"
no_kaggle = pytest.mark.skipif(not TEST.exists() or not SAMPLE.exists(),
                               reason="data/kaggle/test.csv or sample_submission.csv missing: download them from the Kaggle Data tab")

# Recorded result (card 2, formal run 2026-12-13): validation MAPE in % per product group
RECORDED_MAPE = {1: 20.71, 2: 11.69, 3: 18.07, 4: 23.33, 5: 13.72, 6: 46.43}


@pytest.fixture(scope="module")
def kiel_week_days(kiel_week):
    return pd.DatetimeIndex(kiel_week["Datum"])


@pytest.fixture(scope="module")
def model(sales, kiel_week_days):
    train, _ = data.split(sales)
    return cr.CalendarRegression(kiel_week_days).fit(train)


@pytest.fixture(scope="module")
def predictions():
    assert PREDICTIONS.exists(), f"{PREDICTIONS.name} not written yet: run 3_Model/card2_calendar_regression.ipynb"
    return pd.read_csv(PREDICTIONS, parse_dates=["Datum"])


# Holidays: the computed list against dates typed in from the official calendar
def test_holidays_2016_and_2018_match_the_official_calendar():
    official = {
        2016: ["2016-01-01", "2016-03-25", "2016-03-28", "2016-05-01", "2016-05-05", "2016-05-16",
               "2016-10-03", "2016-12-25", "2016-12-26"],
        2018: ["2018-01-01", "2018-03-30", "2018-04-02", "2018-05-01", "2018-05-10", "2018-05-21",
               "2018-10-03", "2018-10-31", "2018-12-25", "2018-12-26"],
    }
    h = cr.sh_holidays()
    for year, days in official.items():
        assert list(h[h.year == year]) == list(pd.to_datetime(days))


def test_36_holidays_in_the_training_years():
    h = cr.sh_holidays()
    assert h.to_series().between(data.TRAIN_START, data.TRAIN_END).sum() == 36


def test_reformation_day_in_2017_and_from_2018_only():
    h = set(cr.sh_holidays())
    assert all(pd.Timestamp(y, 10, 31) not in h for y in range(2013, 2017))
    assert all(pd.Timestamp(y, 10, 31) in h for y in range(2017, 2020))


@no_kaggle
def test_kaggle_test_file_has_no_row_on_reformation_day_2018():
    test = pd.read_csv(TEST, parse_dates=["Datum"])
    assert not (test["Datum"] == "2018-10-31").any()        # bakery closed, consistent with the holiday list


def test_day_before_and_after_count_calendar_days(kiel_week_days):
    # Easter Monday 2016 is 28 March: 27 March is the day before, 29 March the day after (Good Friday 25 March)
    rows = pd.DataFrame({"Datum": pd.to_datetime(["2016-03-24", "2016-03-26", "2016-03-27", "2016-03-29"]),
                         "Warengruppe": 1})
    X = cr.calendar_features(rows, kiel_week_days)
    assert X["day_before_holiday"].tolist() == [1, 0, 1, 0]
    assert X["day_after_holiday"].tolist() == [0, 1, 0, 1]
    assert X["holiday_open"].tolist() == [0, 0, 0, 0]


# Inputs: one-hot blocks and no forbidden columns
def test_exactly_one_weekday_and_one_month_column_per_row(sales, kiel_week_days):
    X = cr.calendar_features(sales, kiel_week_days)
    assert (X.filter(regex="^wd_").sum(axis=1) == 1).all()
    assert (X.filter(regex="^m_").sum(axis=1) == 1).all()


def test_no_sales_or_weather_column_in_the_inputs(model):
    allowed = ("trend_years", "holiday_open", "day_before_holiday", "day_after_holiday", "kiwo_g", "wd_g", "m_g")
    assert all(c.startswith(allowed) for c in model.columns)
    weather = {"Bewoelkung", "Temperatur", "Windgeschwindigkeit", "Wettercode", "Umsatz"}
    assert not weather & set(model.columns)


# Fitted on training rows only
def test_fit_refuses_validation_rows(sales, kiel_week_days):
    with pytest.raises(ValueError, match="training data only"):
        cr.CalendarRegression(kiel_week_days).fit(sales)


def test_changing_validation_sales_does_not_change_the_coefficients(sales, kiel_week_days, model):
    _, val = data.split(sales)
    shuffled = sales.copy()
    shuffled.loc[val.index, "Umsatz"] = shuffled.loc[val.index, "Umsatz"].sample(frac=1, random_state=1).values
    train_again, _ = data.split(shuffled)
    again = cr.CalendarRegression(kiel_week_days).fit(train_again)
    pd.testing.assert_series_equal(again.coef, model.coef)
    assert cr.TREND_ORIGIN == data.TRAIN_START


def test_one_weekday_effect_matches_a_hand_computed_ratio(sales, model):
    """Sunday vs Monday for rolls in the model, against the same ratio of geometric means from the raw rows.
    Both use only the training years; they agree closely because holidays and Kiel Week are few days."""
    train, _ = data.split(sales)
    rolls = train[train["Warengruppe"] == 2]
    logs = np.log(rolls["Umsatz"]).groupby(rolls["Datum"].dt.dayofweek).mean()
    by_hand = np.exp(logs[6] - logs[0])
    in_model = np.exp(model.coef["wd_g2_6"] - model.coef["wd_g2_0"])
    assert in_model == pytest.approx(by_hand, rel=0.05)


# Validation predictions
def test_prediction_file_has_the_same_rows_as_card_1(sales, predictions):
    card1 = pd.read_csv(CARD1)
    assert len(predictions) == 1841
    assert predictions["id"].is_unique
    assert set(predictions["id"]) == set(card1["id"])
    assert predictions["prediction"].notna().all()
    assert (predictions["prediction"] > 0).all()


def test_prediction_file_matches_the_model(sales, model, predictions):
    _, val = data.split(sales)
    expected = model.predict(val).set_axis(val["id"]).sort_index()
    got = predictions.set_index("id")["prediction"].sort_index()
    pd.testing.assert_series_equal(got, expected, check_names=False, check_index_type=False)


def test_recorded_mape_per_group_reproduces(predictions):
    for group, recorded in RECORDED_MAPE.items():
        g = predictions[predictions["Warengruppe"] == group]
        mape = ((g["Umsatz"] - g["prediction"]).abs() / g["Umsatz"]).mean() * 100     # computed without bakery.metrics
        assert mape == pytest.approx(recorded, abs=0.01), f"group {group}"


# Kaggle file: same checks as check 11
@no_kaggle
def test_kaggle_submission_has_the_template_columns_and_ids():
    assert SUBMISSION.exists(), f"{SUBMISSION.name} not written yet: run 3_Model/card2_calendar_regression.ipynb"
    sub, sample = pd.read_csv(SUBMISSION), pd.read_csv(SAMPLE)
    assert list(sub.columns) == list(sample.columns)
    assert sub["id"].tolist() == sample["id"].tolist()
    assert sub["Umsatz"].notna().all()
    assert (sub["Umsatz"] > 0).all()


@no_kaggle
def test_kaggle_submission_comes_from_the_training_fit(model):
    sub = pd.read_csv(SUBMISSION).set_index("id")["Umsatz"]
    test = pd.read_csv(TEST, parse_dates=["Datum"]).set_index("id")
    expected = model.predict(test)
    pd.testing.assert_series_equal(sub.loc[expected.index], expected, check_names=False)
