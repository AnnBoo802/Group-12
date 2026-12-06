"""Checks on the seasonal baseline and its predictions (card 1; canvas block 8, checks 6, 9 and 10;
analysis plan checkpoints 5 and 6).

The prediction file is written by 2_BaselineModel/seasonal_baseline.ipynb. If a check here fails after
the notebook was changed, the baseline is no longer the one recorded in experiments/LOG.md.
"""

from pathlib import Path

import pandas as pd
import pytest

from bakery import baseline, data, metrics

PREDICTIONS = Path(__file__).resolve().parents[1] / "2_BaselineModel" / "predictions" / "seasonal_baseline_validation.csv"

# Recorded known result (card 1, first run 2026-12-06): validation MAPE in % per product group
RECORDED_MAPE = {1: 19.91, 2: 18.87, 3: 21.03, 4: 25.66, 5: 19.68, 6: 54.31}


@pytest.fixture(scope="module")
def table(sales):
    train, _ = data.split(sales)
    return baseline.fit(train)


@pytest.fixture(scope="module")
def predictions():
    return pd.read_csv(PREDICTIONS, parse_dates=["Datum"])


# Check 9: the baseline is fitted on training data only
def test_fit_refuses_validation_rows(sales):
    with pytest.raises(ValueError, match="training data only"):
        baseline.fit(sales)


def test_changing_validation_sales_does_not_change_the_baseline(sales, table):
    _, val = data.split(sales)
    shuffled = sales.copy()
    shuffled.loc[val.index, "Umsatz"] = shuffled.loc[val.index, "Umsatz"].sample(frac=1, random_state=1).values
    train_again, _ = data.split(shuffled)
    pd.testing.assert_frame_equal(baseline.fit(train_again), table)


def test_one_cell_matches_a_hand_computed_average(sales, table):
    # Bread on Mondays in January, training years only, computed without the bakery module
    rows = sales[(sales["Warengruppe"] == 1) & (sales["Datum"].dt.dayofweek == 0) & (sales["Datum"].dt.month == 1)
                 & (sales["Datum"] <= "2017-07-31")]
    cell = table[(table["Warengruppe"] == 1) & (table["weekday"] == 0) & (table["month"] == 1)]
    assert cell["baseline"].item() == pytest.approx(rows["Umsatz"].mean())
    assert cell["n_days"].item() == len(rows)


# Checkpoint 5: one prediction per validation row, none missing, all above 0
def test_prediction_file_has_one_valid_prediction_per_validation_row(sales, predictions):
    _, val = data.split(sales)
    assert len(predictions) == len(val) == 1841
    assert predictions["id"].is_unique
    assert set(predictions["id"]) == set(val["id"])
    assert predictions["prediction"].notna().all()
    assert (predictions["prediction"] > 0).all()


# Check 6 (second part): no forecast for a closed day
def test_no_prediction_for_a_closed_day(sales, predictions):
    calendar = pd.date_range(data.VAL_START, data.VAL_END)
    closed = calendar.difference(sales["Datum"].unique())
    assert len(closed) > 0                                   # the validation year has closed days
    assert not predictions["Datum"].isin(closed).any()


def test_prediction_file_matches_the_baseline(sales, table, predictions):
    _, val = data.split(sales)
    expected = baseline.predict(table, val).set_axis(val["id"]).sort_index()
    got = predictions.set_index("id")["prediction"].sort_index()
    pd.testing.assert_series_equal(got, expected, check_names=False, check_index_type=False)


# Checkpoint 6: metrics on validation rows only; the recorded baseline result reproduces
def test_mape_on_a_hand_example():
    assert metrics.mape(pd.Series([100.0, 200.0]), pd.Series([110.0, 150.0])) == pytest.approx(17.5)
    assert metrics.bias_pct(pd.Series([100.0, 100.0]), pd.Series([120.0, 100.0])) == pytest.approx(10.0)


def test_recorded_baseline_mape_reproduces(predictions):
    assert predictions["Datum"].between(data.VAL_START, data.VAL_END).all()     # validation rows only
    result = predictions.groupby("Warengruppe").apply(
        lambda g: round(metrics.mape(g["Umsatz"], g["prediction"]), 2), include_groups=False)
    assert result.to_dict() == RECORDED_MAPE


# Check 10: weekday order in outputs is Monday–Sunday
def test_weekday_table_is_ordered_monday_to_sunday(predictions):
    assert list(metrics.by_weekday(predictions).index) == data.WEEKDAYS
