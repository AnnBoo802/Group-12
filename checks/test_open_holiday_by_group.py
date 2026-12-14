"""Checks on card 3, the open-holiday flag per product group (issues/03-holiday-flags.md, "Checks").

Card 3 = card 2 with the shared flag `holiday_open` replaced by one open-holiday flag per product group.
The prediction files are written by 3_Model/card3_open_holiday_by_group.ipynb.
The Kaggle checks are skipped on laptops without data/kaggle/ (competition rules, DECISIONS.md 2026-12-06).
"""

from pathlib import Path

import pandas as pd
import pytest

from bakery import calendar_regression as cr
from bakery import data

ROOT = Path(__file__).resolve().parents[1]
PREDICTIONS = ROOT / "3_Model" / "predictions" / "card3_open_holiday_by_group_validation.csv"
CARD1 = ROOT / "2_BaselineModel" / "predictions" / "seasonal_baseline_validation.csv"
CARD2 = ROOT / "3_Model" / "predictions" / "card2_calendar_regression_validation.csv"
KAGGLE = ROOT / "data" / "kaggle"
TEST, SAMPLE = KAGGLE / "test.csv", KAGGLE / "sample_submission.csv"
SUBMISSION = KAGGLE / "submission_card3_open_holiday_by_group.csv"
no_kaggle = pytest.mark.skipif(not TEST.exists() or not SAMPLE.exists(),
                               reason="data/kaggle/test.csv or sample_submission.csv missing: download them from the Kaggle Data tab")

# Open holidays in the validation year on which the bakery had sales, typed in from the calendar:
# German Unity Day, Easter Monday 2018, Ascension 2018.
OPEN_HOLIDAYS_VALIDATION = pd.to_datetime(["2017-10-03", "2018-04-02", "2018-05-10"])


@pytest.fixture(scope="module")
def kiel_week_days(kiel_week):
    return pd.DatetimeIndex(kiel_week["Datum"])


@pytest.fixture(scope="module")
def card2_model(sales, kiel_week_days):
    train, _ = data.split(sales)
    return cr.CalendarRegression(kiel_week_days).fit(train)


@pytest.fixture(scope="module")
def model(sales, kiel_week_days):
    train, _ = data.split(sales)
    return cr.CalendarRegression(kiel_week_days, open_holiday_by_group=True).fit(train)


@pytest.fixture(scope="module")
def predictions():
    assert PREDICTIONS.exists(), f"{PREDICTIONS.name} not written yet: run 3_Model/card3_open_holiday_by_group.ipynb"
    return pd.read_csv(PREDICTIONS, parse_dates=["Datum"])


# Card 2 is not changed by this card
def test_option_switched_off_gives_card_2_exactly(sales, kiel_week_days, card2_model):
    train, val = data.split(sales)
    off = cr.CalendarRegression(kiel_week_days, open_holiday_by_group=False).fit(train)
    pd.testing.assert_series_equal(off.coef, card2_model.coef)
    committed = pd.read_csv(CARD2).set_index("id")["prediction"].sort_index()
    again = off.predict(val).set_axis(val["id"]).sort_index()
    pd.testing.assert_series_equal(again, committed, check_names=False, check_index_type=False, rtol=1e-9)


# The new inputs
def test_per_group_flags_add_up_to_the_shared_flag(sales, kiel_week_days):
    shared = cr.calendar_features(sales, kiel_week_days)
    split = cr.calendar_features(sales, kiel_week_days, open_holiday_by_group=True)
    per_group = split.filter(regex="^holiday_open_g")
    assert list(per_group.columns) == [f"holiday_open_g{g}" for g in range(1, 7)]
    assert "holiday_open" not in split.columns
    assert per_group.isin([0, 1]).all().all()
    assert (per_group.sum(axis=1) <= 1).all()
    assert (per_group.sum(axis=1) == shared["holiday_open"]).all()
    # a flag is only 1 for its own product group
    for g in range(1, 7):
        assert (sales.loc[per_group[f"holiday_open_g{g}"] == 1, "Warengruppe"] == g).all()


def test_the_model_has_four_more_inputs_than_card_2(model, card2_model):
    added = set(model.columns) - set(card2_model.columns)
    removed = set(card2_model.columns) - set(model.columns)
    assert added == {f"holiday_open_g{g}" for g in data.MAIN_GROUPS}      # seasonal bread is never open on a holiday
    assert removed == {"holiday_open"}
    assert len(model.columns) == len(card2_model.columns) + 4


def test_sample_sizes_of_the_holiday_days(sales, kiel_week_days):
    train, val = data.split(sales)
    open_train = train.loc[cr.calendar_features(train, kiel_week_days)["holiday_open"] == 1, "Datum"].unique()
    assert len(open_train) == 17
    Xv = cr.calendar_features(val, kiel_week_days)
    open_val = pd.DatetimeIndex(val.loc[Xv["holiday_open"] == 1, "Datum"].unique()).sort_values()
    assert list(open_val) == list(OPEN_HOLIDAYS_VALIDATION)
    related = Xv[cr.HOLIDAY_FLAGS].sum(axis=1) > 0
    assert val.loc[related, "Datum"].nunique() == 21
    assert (related & val["Warengruppe"].isin(data.MAIN_GROUPS)).sum() == 105


# Fitted on training rows only
def test_fit_refuses_validation_rows(sales, kiel_week_days):
    with pytest.raises(ValueError, match="training data only"):
        cr.CalendarRegression(kiel_week_days, open_holiday_by_group=True).fit(sales)


def test_changing_validation_sales_does_not_change_the_coefficients(sales, kiel_week_days, model):
    _, val = data.split(sales)
    shuffled = sales.copy()
    shuffled.loc[val.index, "Umsatz"] = shuffled.loc[val.index, "Umsatz"].sample(frac=1, random_state=1).values
    train_again, _ = data.split(shuffled)
    again = cr.CalendarRegression(kiel_week_days, open_holiday_by_group=True).fit(train_again)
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


def test_only_holiday_related_days_differ_from_card_2(predictions, sales, kiel_week_days):
    """Weak plausibility check. Splitting the open-holiday flag can move every coefficient a little (least squares refits all of them),
    so forecasts may differ on any day; but they must differ most on the open holidays themselves."""
    card2 = pd.read_csv(CARD2, parse_dates=["Datum"]).set_index("id")["prediction"]
    p = predictions.set_index("id")
    change = (p["prediction"] / card2.loc[p.index] - 1).abs()
    on_open = p["Datum"].isin(OPEN_HOLIDAYS_VALIDATION)
    assert change[on_open].mean() > change[~on_open].mean()


def test_the_gain_comes_from_the_open_holidays(predictions, kiel_week_days):
    """Diagnosis of the surprise in the first run (experiments/LOG.md, card 3): card 3 was 4.44 points better than
    card 2 on the holiday-related days, although it changes only the open-holiday flag. If the gain is real, it must
    sit on the 15 open-holiday rows, and the days before/after and all other days must stay close to card 2.
    The thresholds (−10 points, ±0.5) were set AFTER seeing the result: this locks in the diagnosis, it does not prove it."""
    card2 = pd.read_csv(CARD2).set_index("id")["prediction"]
    p = predictions.set_index("id")
    p = p[p["Warengruppe"].isin(data.MAIN_GROUPS)]
    X = cr.calendar_features(p.reset_index(), kiel_week_days).set_index(p.index)
    ape2 = (p["Umsatz"] - card2.loc[p.index]).abs() / p["Umsatz"] * 100        # computed without bakery.metrics
    ape3 = (p["Umsatz"] - p["prediction"]).abs() / p["Umsatz"] * 100
    on_open = X["holiday_open"] == 1
    before_after = (X[cr.HOLIDAY_FLAGS].sum(axis=1) > 0) & ~on_open
    assert on_open.sum() == 15 and before_after.sum() == 90
    assert ape3[on_open].mean() < ape2[on_open].mean() - 10                # the open holidays carry the gain
    assert abs(ape3[before_after].mean() - ape2[before_after].mean()) < 0.5
    other = ~on_open & ~before_after
    assert abs(ape3[other].mean() - ape2[other].mean()) < 0.5


# Recorded result (card 3, run 2026-12-13): validation MAPE in % per product group. Locks in the run (after the run);
# the numbers were recomputed independently in the review (experiments/LOG.md).
RECORDED_MAPE = {1: 19.26, 2: 11.63, 3: 17.94, 4: 23.42, 5: 13.73, 6: 46.43}


def test_recorded_mape_per_group_reproduces(predictions):
    for group, recorded in RECORDED_MAPE.items():
        g = predictions[predictions["Warengruppe"] == group]
        mape = ((g["Umsatz"] - g["prediction"]).abs() / g["Umsatz"]).mean() * 100     # computed without bakery.metrics
        assert mape == pytest.approx(recorded, abs=0.01), f"group {group}"


# Kaggle file: same checks as check 11
@no_kaggle
def test_kaggle_submission_has_the_template_columns_and_ids():
    assert SUBMISSION.exists(), f"{SUBMISSION.name} not written yet: run 3_Model/card3_open_holiday_by_group.ipynb"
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
