"""Checks on card 4, the Kiel Week removal test (issues/04-kiel-week.md, "Checks").

Card 4 = card 2 without Kiel Week × product group. No shared code changes: the model gets an empty list of
Kiel Week dates. The prediction files are written by 3_Model/card4_kiel_week_removal.ipynb.
The Kaggle checks are skipped on laptops without data/kaggle/ (competition rules, DECISIONS.md 2026-12-06).
"""

from pathlib import Path

import pandas as pd
import pytest

from bakery import calendar_regression as cr
from bakery import data

ROOT = Path(__file__).resolve().parents[1]
PREDICTIONS = ROOT / "3_Model" / "predictions" / "card4_kiel_week_removal_validation.csv"
CARD1 = ROOT / "2_BaselineModel" / "predictions" / "seasonal_baseline_validation.csv"
CARD2 = ROOT / "3_Model" / "predictions" / "card2_calendar_regression_validation.csv"
KAGGLE = ROOT / "data" / "kaggle"
TEST, SAMPLE = KAGGLE / "test.csv", KAGGLE / "sample_submission.csv"
SUBMISSION = KAGGLE / "submission_card4_kiel_week_removal.csv"
no_kaggle = pytest.mark.skipif(not TEST.exists() or not SAMPLE.exists(),
                               reason="data/kaggle/test.csv or sample_submission.csv missing: download them from the Kaggle Data tab")

# Kiel Week 2018, typed in from the official dates (Kieler Woche 16–24 June 2018)
KIEL_WEEK_VALIDATION = pd.date_range("2018-06-16", "2018-06-24")
NO_KIEL_WEEK = pd.DatetimeIndex([])


@pytest.fixture(scope="module")
def kiel_week_days(kiel_week):
    return pd.DatetimeIndex(kiel_week["Datum"])


@pytest.fixture(scope="module")
def card2_model(sales, kiel_week_days):
    train, _ = data.split(sales)
    return cr.CalendarRegression(kiel_week_days).fit(train)


@pytest.fixture(scope="module")
def model(sales):
    train, _ = data.split(sales)
    return cr.CalendarRegression(NO_KIEL_WEEK).fit(train)


@pytest.fixture(scope="module")
def predictions():
    assert PREDICTIONS.exists(), f"{PREDICTIONS.name} not written yet: run 3_Model/card4_kiel_week_removal.ipynb"
    return pd.read_csv(PREDICTIONS, parse_dates=["Datum"])


# Sample size
def test_validation_year_has_the_9_official_kiel_week_days(kiel_week_days):
    in_val = kiel_week_days[(kiel_week_days >= data.VAL_START) & (kiel_week_days <= data.VAL_END)]
    assert list(in_val.sort_values()) == list(KIEL_WEEK_VALIDATION)


def test_45_validation_rows_of_groups_1_to_5_fall_in_kiel_week(sales):
    _, val = data.split(sales)
    on_kw = val["Datum"].isin(KIEL_WEEK_VALIDATION) & val["Warengruppe"].isin(data.MAIN_GROUPS)
    assert on_kw.sum() == 45


# The removal: exactly the Kiel Week columns go, nothing else changes
def test_model_without_kiel_week_has_card_2_columns_minus_kiel_week(model, card2_model):
    assert not [c for c in model.columns if c.startswith("kiwo_")]
    removed = set(card2_model.columns) - set(model.columns)
    assert removed == {f"kiwo_g{g}" for g in data.MAIN_GROUPS}          # seasonal bread has no row in Kiel Week
    assert set(model.columns) - set(card2_model.columns) == set()
    assert [c for c in card2_model.columns if c in set(model.columns)] == model.columns   # same order


# Fitted on training rows only
def test_fit_refuses_validation_rows(sales):
    with pytest.raises(ValueError, match="training data only"):
        cr.CalendarRegression(NO_KIEL_WEEK).fit(sales)


def test_changing_validation_sales_does_not_change_the_coefficients(sales, model):
    _, val = data.split(sales)
    shuffled = sales.copy()
    shuffled.loc[val.index, "Umsatz"] = shuffled.loc[val.index, "Umsatz"].sample(frac=1, random_state=1).values
    train_again, _ = data.split(shuffled)
    again = cr.CalendarRegression(NO_KIEL_WEEK).fit(train_again)
    pd.testing.assert_series_equal(again.coef, model.coef)


# Validation predictions
def test_prediction_file_has_the_same_rows_as_card_1(predictions):
    card1 = pd.read_csv(CARD1)
    assert len(predictions) == 1841
    assert predictions["id"].is_unique
    assert set(predictions["id"]) == set(card1["id"])
    assert predictions["prediction"].notna().all()
    assert (predictions["prediction"] > 0).all()


def test_prediction_file_matches_the_model(sales, model, predictions):
    """Reproducibility, not an independent truth: the file must come from this code."""
    _, val = data.split(sales)
    expected = model.predict(val).set_axis(val["id"]).sort_index()
    got = predictions.set_index("id")["prediction"].sort_index()
    pd.testing.assert_series_equal(got, expected, check_names=False, check_index_type=False, rtol=1e-9)


def test_forecasts_change_most_in_kiel_week(predictions):
    """Sanity check, not evidence (threshold chosen after the run): removing Kiel Week refits all coefficients a
    little, but the forecasts must move most on Kiel Week days."""
    card2 = pd.read_csv(CARD2).set_index("id")["prediction"]
    p = predictions.set_index("id")
    change = (p["prediction"] / card2.loc[p.index] - 1).abs()
    on_kw = p["Datum"].isin(KIEL_WEEK_VALIDATION)
    assert change[on_kw].mean() > 5 * change[~on_kw].mean()


# Recorded result (card 4, run 2026-12-13): validation MAPE in % per product group. Locks in the run (after the run);
# the numbers were recomputed independently in the review (experiments/LOG.md).
RECORDED_MAPE = {1: 20.70, 2: 11.85, 3: 18.27, 4: 23.28, 5: 13.67, 6: 46.40}


def test_recorded_mape_per_group_reproduces(predictions):
    for group, recorded in RECORDED_MAPE.items():
        g = predictions[predictions["Warengruppe"] == group]
        mape = ((g["Umsatz"] - g["prediction"]).abs() / g["Umsatz"]).mean() * 100     # computed without bakery.metrics
        assert mape == pytest.approx(recorded, abs=0.01), f"group {group}"


# Kaggle file: same checks as check 11
@no_kaggle
def test_kaggle_submission_has_the_template_columns_and_ids():
    assert SUBMISSION.exists(), f"{SUBMISSION.name} not written yet: run 3_Model/card4_kiel_week_removal.ipynb"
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
    pd.testing.assert_series_equal(sub.loc[expected.index], expected, check_names=False, rtol=1e-9)
