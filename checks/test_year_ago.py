"""Checks on card 9, the year-ago input "same month last year" (issues/09-year-ago-level.md, section "Checks").

The prediction files are written by 3_Model/card9_year_ago.ipynb. The Kaggle checks are skipped on laptops
without data/kaggle/ (competition rules, DECISIONS.md 2026-12-06).
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from bakery import calendar_regression as cr
from bakery import data, planning, year_ago

ROOT = Path(__file__).resolve().parents[1]
PREDICTIONS = ROOT / "3_Model" / "predictions" / "card9_year_ago_validation.csv"
CARD1 = ROOT / "2_BaselineModel" / "predictions" / "seasonal_baseline_validation.csv"
KAGGLE = ROOT / "data" / "kaggle"
TEST, SAMPLE = KAGGLE / "test.csv", KAGGLE / "sample_submission.csv"
SUBMISSION = KAGGLE / "submission_card9_year_ago.csv"
no_kaggle = pytest.mark.skipif(not TEST.exists() or not SAMPLE.exists(),
                               reason="data/kaggle/test.csv or sample_submission.csv missing: download them from the Kaggle Data tab")

# Recorded result (card 9, run 2026-12-13): validation MAPE in % per product group
RECORDED_MAPE = {1: 20.99, 2: 11.70, 3: 18.20, 4: 23.60, 5: 13.80, 6: 46.52}


def card9(sales, kiel_week):
    train, _ = data.split(sales)
    return cr.CalendarRegression(pd.DatetimeIndex(kiel_week["Datum"]),
                                 extra=lambda rows: year_ago.same_month_last_year(rows, sales)).fit(train)


@pytest.fixture(scope="module")
def model(sales, kiel_week):
    return card9(sales, kiel_week)


@pytest.fixture(scope="module")
def predictions():
    assert PREDICTIONS.exists(), f"{PREDICTIONS.name} not written yet: run 3_Model/card9_year_ago.ipynb"
    return pd.read_csv(PREDICTIONS, parse_dates=["Datum"])


# Check 8: the year-ago input is known on the planning day
def test_year_ago_input_obeys_the_m_minus_1_rule(sales):
    planning.assert_known_on_planning_day(sales["Datum"], year_ago.source_last_day(sales))


@no_kaggle
def test_year_ago_input_obeys_the_m_minus_1_rule_in_the_kaggle_year():
    test = pd.read_csv(TEST, parse_dates=["Datum"])
    planning.assert_known_on_planning_day(test["Datum"], year_ago.source_last_day(test))


def test_the_guard_would_catch_a_too_recent_input(sales):
    # Same month this year (instead of last year) is not known yet: the guard must refuse it
    too_recent = sales["Datum"].dt.to_period("M").dt.end_time.dt.normalize()
    with pytest.raises(AssertionError):
        planning.assert_known_on_planning_day(sales["Datum"], too_recent)


# The value itself: by calendar month, against a hand computation from the raw rows
def test_one_value_matches_a_hand_computed_month_average(sales):
    row = sales[(sales["Warengruppe"] == 2) & (sales["Datum"] == "2015-03-10")]
    march_2014 = sales[(sales["Warengruppe"] == 2) & (sales["Datum"] >= "2014-03-01") & (sales["Datum"] <= "2014-03-31")]
    got = year_ago.same_month_last_year(row, sales)
    assert np.exp(got["log_year_ago"].item()) == pytest.approx(march_2014["Umsatz"].mean())
    assert got["year_ago_missing"].item() == 0


def test_all_days_of_a_month_get_the_same_value(sales):
    # By calendar month, not by shifting rows: closed days in between do not change the value
    rows = sales[(sales["Warengruppe"] == 1) & (sales["Datum"].dt.to_period("M") == "2016-12")]
    assert year_ago.same_month_last_year(rows, sales)["log_year_ago"].nunique() == 1


def test_missing_only_in_the_first_training_year_and_one_seasonal_bread_day(sales):
    f = year_ago.same_month_last_year(sales, sales)
    missing = sales[f["year_ago_missing"] == 1]
    first_year = missing["Datum"] <= "2014-06-30"
    assert (f.loc[missing.index, "log_year_ago"] == 0).all()
    assert missing.loc[~first_year, "id"].tolist() == [1710306]    # seasonal bread, 30 Oct 2017: none sold in Oct 2016


# Fitted on training rows only
def test_changing_validation_sales_does_not_change_the_coefficients(sales, kiel_week, model):
    _, val = data.split(sales)
    shuffled = sales.copy()
    shuffled.loc[val.index, "Umsatz"] = shuffled.loc[val.index, "Umsatz"].sample(frac=1, random_state=1).values
    pd.testing.assert_series_equal(card9(shuffled, kiel_week).coef, model.coef)


def test_only_one_input_added_to_card_2(sales, kiel_week, model):
    train, _ = data.split(sales)
    card2 = cr.CalendarRegression(pd.DatetimeIndex(kiel_week["Datum"])).fit(train)
    assert set(model.columns) - set(card2.columns) == {"log_year_ago", "year_ago_missing"}
    assert set(card2.columns) <= set(model.columns)


# Validation predictions
def test_prediction_file_has_the_same_rows_as_card_1(predictions):
    card1 = pd.read_csv(CARD1)
    assert len(predictions) == 1841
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
        mape = ((g["Umsatz"] - g["prediction"]).abs() / g["Umsatz"]).mean() * 100
        assert mape == pytest.approx(recorded, abs=0.01), f"group {group}"


# Kaggle file: same checks as check 11
@no_kaggle
def test_kaggle_submission_has_the_template_columns_and_ids():
    assert SUBMISSION.exists(), f"{SUBMISSION.name} not written yet: run 3_Model/card9_year_ago.ipynb"
    sub, sample = pd.read_csv(SUBMISSION), pd.read_csv(SAMPLE)
    assert list(sub.columns) == list(sample.columns)
    assert sub["id"].tolist() == sample["id"].tolist()
    assert sub["Umsatz"].notna().all() and (sub["Umsatz"] > 0).all()


@no_kaggle
def test_kaggle_submission_comes_from_the_training_fit(model):
    sub = pd.read_csv(SUBMISSION).set_index("id")["Umsatz"]
    test = pd.read_csv(TEST, parse_dates=["Datum"]).set_index("id")
    expected = model.predict(test)
    pd.testing.assert_series_equal(sub.loc[expected.index], expected, check_names=False)
