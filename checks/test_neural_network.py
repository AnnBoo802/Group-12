"""Checks on card 11, the neural network on card 10 A's inputs (issues/11-neural-network.md, "Checks").

The prediction file is written by 3_Model/card11_neural_network.ipynb. Checks that need TensorFlow are skipped
where it is not installed; the Kaggle checks are skipped without data/kaggle/.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from bakery import calendar_regression as cr
from bakery import data, metrics
from bakery import network as nw

ROOT = Path(__file__).resolve().parents[1]
PREDICTIONS = ROOT / "3_Model" / "predictions" / "card11_neural_network_validation.csv"
CARD1 = ROOT / "2_BaselineModel" / "predictions" / "seasonal_baseline_validation.csv"
RUNS = ROOT / "experiments" / "card11_runs.csv"
KAGGLE = ROOT / "data" / "kaggle"
TEST, SAMPLE = KAGGLE / "test.csv", KAGGLE / "sample_submission.csv"
SUBMISSION = KAGGLE / "submission_card11_neural_network.csv"
no_kaggle = pytest.mark.skipif(not TEST.exists() or not SAMPLE.exists(),
                               reason="data/kaggle/test.csv or sample_submission.csv missing: download them from the Kaggle Data tab")
SEEDS = [0, 1, 2]
# Groups 1–5 validation MAPE per seed, recorded in experiments/LOG.md (2026-12-19).
RECORDED_MAPE = {0: 16.73, 1: 16.57, 2: 16.95}


@pytest.fixture(scope="module")
def kiel_week_days(kiel_week):
    return pd.DatetimeIndex(kiel_week["Datum"])


@pytest.fixture(scope="module")
def prep(sales, kiel_week_days):
    train, _ = data.split(sales)
    return nw.prepare(train, kiel_week_days)


# Inputs and preprocessing
def test_inputs_are_card_10a_design(sales, kiel_week_days, prep):
    train, val = data.split(sales)
    a = cr.CalendarRegression(kiel_week_days, open_holiday_by_group=True, trend="frozen").fit(train)
    assert prep.columns == list(a.columns) and len(prep.columns) == 113
    X = prep.inputs(val)
    binary = [i for i, c in enumerate(prep.columns) if c not in nw.SCALED_COLUMNS]
    np.testing.assert_array_equal(X[:, binary], a.design(val).to_numpy(float)[:, binary])


def test_only_the_trend_is_scaled_and_with_training_statistics(sales, prep):
    train, _ = data.split(sales)
    t = prep.columns.index("trend_years")
    x = prep.inputs(train)[:, t]
    assert abs(x.mean()) < 1e-5 and abs(x.std() - 1) < 1e-5
    assert nw.SCALED_COLUMNS == ["trend_years"]


def test_scaling_statistics_come_from_training_rows_only(sales, kiel_week_days, prep):
    train, val = data.split(sales)
    with pytest.raises(ValueError):
        nw.prepare(sales, kiel_week_days)                          # refuses rows outside the training years
    # independent source: the statistics recomputed by hand from the training rows, and they differ from train + validation
    log_train = np.log(train["Umsatz"].to_numpy())
    log_both = np.log(pd.concat([train, val])["Umsatz"].to_numpy())
    assert prep.y_mean == pytest.approx(log_train.mean()) and prep.y_std == pytest.approx(log_train.std())
    assert abs(prep.y_mean - log_both.mean()) > 1e-3
    years = (train["Datum"] - cr.TREND_ORIGIN).dt.days / 365.25
    assert prep.x_mean["trend_years"] == pytest.approx(years.mean())


def test_validation_turnover_does_not_change_the_inputs(sales, prep):
    _, val = data.split(sales)
    shuffled = val.assign(Umsatz=val["Umsatz"].sample(frac=1, random_state=0).values)
    np.testing.assert_array_equal(prep.inputs(shuffled), prep.inputs(val))


def test_final_runs_follow_the_early_stopping_rule():
    """Final version (card): lr 0.0003, patience 10, at most 200 epochs, best epoch = lowest validation loss."""
    import json
    log = pd.read_csv(RUNS)
    for seed, run in log[log["step"] == "final"].groupby("seed"):
        config = json.loads(run["config"].iloc[0])
        assert config["learning_rate"] == 3e-4 and config["early_stopping_patience"] == 10 and config["epochs"] == 200
        best = int(run.loc[run["val_loss"].idxmin(), "epoch"])
        last = int(run["epoch"].max())
        assert last == best + 10 or last == 200, f"seed {seed}: stopped at {last}, best {best}"


def test_target_round_trip_and_positive_forecasts(sales, prep):
    train, _ = data.split(sales)
    np.testing.assert_allclose(prep.to_turnover(prep.target(train)), train["Umsatz"].to_numpy(), rtol=1e-5)
    assert (prep.to_turnover(np.array([-50.0, 0.0, 50.0])) > 0).all()
    y = prep.target(train)
    assert abs(y.mean()) < 1e-4 and abs(y.std() - 1) < 1e-4


# Seeds (step 1 of the debug sequence)
def test_same_seed_same_weights_other_seed_other_weights():
    pytest.importorskip("tensorflow")
    def weights(seed):
        nw.set_seed(seed)
        return np.concatenate([w.ravel() for w in nw.build_model(113).get_weights()])
    np.testing.assert_array_equal(weights(0), weights(0))
    assert not np.array_equal(weights(0), weights(1))


# Run log and prediction file
def test_run_log_has_every_final_seed():
    log = pd.read_csv(RUNS)
    final = log[log["step"] == "final"]
    assert sorted(final["seed"].unique()) == SEEDS
    assert final.groupby("seed")["epoch"].max().le(200).all()
    assert {"date", "config", "train_loss", "val_loss", "val_mape_groups_1_5"} <= set(log.columns)


def test_prediction_file_has_card_1_ids_and_positive_values():
    p = pd.read_csv(PREDICTIONS)
    card1 = pd.read_csv(CARD1)
    assert len(p) == 1841 and set(p["id"]) == set(card1["id"])
    cols = [f"pred_seed{s}" for s in SEEDS] + ["prediction"]
    assert p[cols].notna().all().all() and (p[cols] > 0).all().all()
    np.testing.assert_allclose(p["prediction"], p[[f"pred_seed{s}" for s in SEEDS]].mean(axis=1))


@pytest.mark.parametrize("seed", SEEDS)
def test_recorded_mape_reproduces(seed):
    if not RECORDED_MAPE:
        pytest.skip("MAPE not recorded yet")
    p = pd.read_csv(PREDICTIONS)
    m = p[p["Warengruppe"].isin(data.MAIN_GROUPS)]
    assert round(metrics.mape(m["Umsatz"], m[f"pred_seed{seed}"]), 2) == RECORDED_MAPE[seed]


@no_kaggle
def test_kaggle_submission_has_the_template_columns_and_ids():
    assert SUBMISSION.exists(), f"{SUBMISSION.name} not written yet: run 3_Model/card11_neural_network.ipynb"
    sub, sample = pd.read_csv(SUBMISSION), pd.read_csv(SAMPLE)
    assert list(sub.columns) == list(sample.columns)
    assert sub["id"].tolist() == sample["id"].tolist()
    assert sub["Umsatz"].notna().all() and (sub["Umsatz"] > 0).all()
