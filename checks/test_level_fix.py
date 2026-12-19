"""Checks on card 10, the level fix (issues/10-level-fix.md, "Checks").

Card 10 = card 3 with only the trend changed: A frozen at the last training day, B log CPI published before
the planning day, C no trend plus a level correction per group from the last training year.
The prediction file is written by 3_Model/card10_level_fix.ipynb.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from bakery import calendar_regression as cr
from bakery import data, metrics

ROOT = Path(__file__).resolve().parents[1]
PREDICTIONS = ROOT / "3_Model" / "predictions" / "card10_level_fix_validation.csv"
CARD1 = ROOT / "2_BaselineModel" / "predictions" / "seasonal_baseline_validation.csv"
CARD3 = ROOT / "3_Model" / "predictions" / "card3_open_holiday_by_group_validation.csv"
A_FILE = ROOT / "3_Model" / "predictions" / "card10_frozen_trend_validation.csv"
KAGGLE = ROOT / "data" / "kaggle"
TEST, SAMPLE = KAGGLE / "test.csv", KAGGLE / "sample_submission.csv"
SUBMISSION = KAGGLE / "submission_card10_frozen_trend.csv"
no_kaggle = pytest.mark.skipif(not TEST.exists() or not SAMPLE.exists(),
                               reason="data/kaggle/test.csv or sample_submission.csv missing: download them from the Kaggle Data tab")
VARIANTS = {"pred_frozen": dict(trend="frozen"), "pred_cpi": dict(trend="cpi"),
            "pred_recent_level": dict(trend="none", recent_level=True)}
# Groups 1–5 validation MAPE recorded in experiments/LOG.md (2026-12-19).
RECORDED_MAPE = {"pred_frozen": 17.01, "pred_cpi": 17.45, "pred_recent_level": 16.97}


@pytest.fixture(scope="module")
def kiel_week_days(kiel_week):
    return pd.DatetimeIndex(kiel_week["Datum"])


@pytest.fixture(scope="module")
def split(sales):
    return data.split(sales)


@pytest.fixture(scope="module")
def card3(split, kiel_week_days):
    return cr.CalendarRegression(kiel_week_days, open_holiday_by_group=True).fit(split[0])


@pytest.fixture(scope="module")
def variants(split, kiel_week_days):
    return {k: cr.CalendarRegression(kiel_week_days, open_holiday_by_group=True, **opt).fit(split[0])
            for k, opt in VARIANTS.items()}


@pytest.fixture(scope="module")
def predictions():
    assert PREDICTIONS.exists(), f"{PREDICTIONS.name} not written yet: run 3_Model/card10_level_fix.ipynb"
    return pd.read_csv(PREDICTIONS, parse_dates=["Datum"])


# Card 3 is not changed by this card
def test_default_options_give_card_3_exactly(split, card3):
    committed = pd.read_csv(CARD3).set_index("id")["prediction"].sort_index()
    again = card3.predict(split[1]).set_axis(split[1]["id"]).sort_index()
    pd.testing.assert_series_equal(again, committed, check_names=False)
    assert card3.trend == "linear" and not card3.recent_level


# A: frozen trend
def test_frozen_has_card_3_coefficients_and_training_forecasts(split, card3, variants):
    pd.testing.assert_series_equal(variants["pred_frozen"].coef, card3.coef)
    train = split[0]
    np.testing.assert_allclose(variants["pred_frozen"].predict(train), card3.predict(train))


def test_frozen_trend_stays_at_last_training_value(split, variants):
    m = variants["pred_frozen"]
    X = m.design(split[1])
    assert m.last_training_day == data.TRAIN_END
    assert np.allclose(X["trend_years"], (data.TRAIN_END - cr.TREND_ORIGIN).days / 365.25)


# B: published CPI
def test_cpi_is_latest_quarter_published_before_planning_day(sales):
    got = cr.published_cpi(sales["Datum"])
    cpi = cr.load_cpi_quarters()
    assert got["cpi_2020_100"].notna().all()
    assert (got["available_from"] <= got["planning_day"]).all()
    # no quarter published later but still on or before the planning day exists (it is the latest one)
    for day in got["planning_day"].drop_duplicates():
        latest = cpi.loc[cpi["available_from"] <= day, "quarter"].iloc[-1]
        assert (got.loc[got["planning_day"] == day, "quarter"] == latest).all()


def test_cpi_never_uses_own_quarter_or_later(sales):
    got = cr.published_cpi(sales["Datum"])
    assert (got["quarter"] < sales["Datum"].dt.to_period("Q").astype(str)).all()


def test_planning_day_is_first_of_previous_month():
    days = pd.Series(pd.to_datetime(["2018-03-01", "2018-03-31", "2018-01-15"]))
    assert cr.planning_day(days).tolist() == list(pd.to_datetime(["2018-02-01", "2018-02-01", "2017-12-01"]))


# C: recent level
def test_recent_level_has_no_trend_and_uses_last_training_year(variants):
    m = variants["pred_recent_level"]
    assert "trend_years" not in m.columns and "log_cpi" not in m.columns
    assert m.recent_year == (pd.Timestamp("2016-08-01"), pd.Timestamp("2017-07-31"))
    assert m.level_offset.abs().max() < 0.2                          # a correction, not a new level


def test_fit_ignores_validation_sales(split, kiel_week_days, variants):
    train, val = split
    shuffled = val.assign(Umsatz=val["Umsatz"].sample(frac=1, random_state=0).values)
    for k, opt in VARIANTS.items():
        again = cr.CalendarRegression(kiel_week_days, open_holiday_by_group=True, **opt).fit(train)
        pd.testing.assert_series_equal(again.coef, variants[k].coef)
        pd.testing.assert_series_equal(again.level_offset, variants[k].level_offset)
        np.testing.assert_allclose(again.predict(shuffled), variants[k].predict(val))


@pytest.mark.parametrize("option", list(VARIANTS))
def test_fit_refuses_validation_rows(sales, kiel_week_days, option):
    with pytest.raises(ValueError):
        cr.CalendarRegression(kiel_week_days, open_holiday_by_group=True, **VARIANTS[option]).fit(sales)


def test_unknown_trend_is_refused(kiel_week_days):
    with pytest.raises(ValueError):
        cr.CalendarRegression(kiel_week_days, trend="quadratic")


# Prediction file
def test_prediction_file_matches_card_1_ids_and_model(split, predictions, variants):
    card1 = pd.read_csv(CARD1)
    assert len(predictions) == 1841 and set(predictions["id"]) == set(card1["id"])
    val = split[1].set_index("id").loc[predictions["id"]].reset_index()
    for col, m in variants.items():
        assert predictions[col].notna().all() and (predictions[col] > 0).all()
        np.testing.assert_allclose(predictions[col], m.predict(val).values)


@pytest.mark.parametrize("col", list(RECORDED_MAPE))
def test_recorded_mape_reproduces(predictions, col):
    main = predictions[predictions["Warengruppe"].isin(data.MAIN_GROUPS)]
    assert round(metrics.mape(main["Umsatz"], main[col]), 2) == RECORDED_MAPE[col]


# Variant A, the team's choice (DECISIONS.md, 2026-12-19): its own validation file and the Kaggle file
def test_frozen_trend_file_has_card_format_and_matches_variant_a(predictions):
    a = pd.read_csv(A_FILE, parse_dates=["Datum"])
    assert list(a.columns) == ["id", "Datum", "Warengruppe", "Umsatz", "prediction"]
    assert a["id"].tolist() == predictions["id"].tolist()
    np.testing.assert_allclose(a["prediction"], predictions["pred_frozen"])


@no_kaggle
def test_kaggle_submission_has_the_template_columns_and_ids():
    assert SUBMISSION.exists(), f"{SUBMISSION.name} not written yet: run 3_Model/card10_level_fix.ipynb"
    sub, sample = pd.read_csv(SUBMISSION), pd.read_csv(SAMPLE)
    assert list(sub.columns) == list(sample.columns)
    assert sub["id"].tolist() == sample["id"].tolist()
    assert sub["Umsatz"].notna().all() and (sub["Umsatz"] > 0).all()


@no_kaggle
def test_kaggle_submission_comes_from_variant_a_training_fit(variants):
    sub = pd.read_csv(SUBMISSION).set_index("id")["Umsatz"]
    test = pd.read_csv(TEST, parse_dates=["Datum"]).set_index("id")
    expected = variants["pred_frozen"].predict(test)
    pd.testing.assert_series_equal(sub.loc[expected.index], expected, check_names=False, rtol=1e-9)
