"""Checks on card 12, the base network for the tuning cards (issues/12-network-base.md, "Checks").

The card's code and files live in 3_Model/card-12-network-base/. Checks that need TensorFlow are skipped where
it is not installed; the Kaggle check is skipped without data/kaggle/.
"""

import ast
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from bakery import calendar_regression as cr
from bakery import data, metrics

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "3_Model" / "card-12-network-base"
sys.path.insert(0, str(FOLDER))
import network_base as nb  # noqa: E402  (the card's own code)

PREDICTIONS = FOLDER / "card12_validation.csv"
RUNS = FOLDER / "runs.csv"
CARD1 = ROOT / "2_BaselineModel" / "predictions" / "seasonal_baseline_validation.csv"
KAGGLE = ROOT / "data" / "kaggle"
TEST, SAMPLE = KAGGLE / "test.csv", KAGGLE / "sample_submission.csv"
SUBMISSION = KAGGLE / "submission_card12_network_base.csv"
no_kaggle = pytest.mark.skipif(not TEST.exists() or not SAMPLE.exists(),
                               reason="data/kaggle/test.csv or sample_submission.csv missing: download them from the Kaggle Data tab")
SEEDS = [0, 1, 2]
# Groups 1–5 validation MAPE per seed, recorded in experiments/LOG.md (2026-12-19).
RECORDED_MAPE = {0: 18.06, 1: 18.11, 2: 18.41}


@pytest.fixture(scope="module")
def kiel_week_days(kiel_week):
    return pd.DatetimeIndex(kiel_week["Datum"])


@pytest.fixture(scope="module")
def prep(sales, kiel_week_days):
    train, _ = data.split(sales)
    return nb.prepare(train, kiel_week_days)


# The card's folder stands alone
def test_card_code_imports_no_other_card_folder():
    tree = ast.parse((FOLDER / "network_base.py").read_text(encoding="utf-8"))
    modules = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module} | \
              {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    assert "bakery.network" not in modules, "card 11's code must not be used"
    allowed = {"random", "dataclasses", "numpy", "pandas", "tensorflow", "bakery", "bakery.data"}
    assert modules <= allowed, f"unexpected imports: {modules - allowed}"
    notebook = (FOLDER / "card12_network_base.ipynb").read_text(encoding="utf-8")
    assert "bakery import network" not in notebook and "card11" not in notebook.replace("card11_neural_network_validation", "")


# Inputs and target scaling
def test_inputs_are_card_10a_design_unscaled(sales, kiel_week_days, prep):
    train, val = data.split(sales)
    a = cr.CalendarRegression(kiel_week_days, open_holiday_by_group=True, trend="frozen").fit(train)
    assert prep.columns == list(a.columns) and len(prep.columns) == 113
    np.testing.assert_allclose(prep.inputs(val), a.design(val).to_numpy(float), rtol=1e-6)


def test_target_scaling_comes_from_training_rows_only(sales, kiel_week_days, prep):
    train, val = data.split(sales)
    with pytest.raises(ValueError):
        nb.prepare(sales, kiel_week_days)
    y = train["Umsatz"].to_numpy()
    assert prep.y_mean == pytest.approx(y.mean()) and prep.y_std == pytest.approx(y.std())
    assert abs(prep.y_mean - pd.concat([train, val])["Umsatz"].mean()) > 0.01
    np.testing.assert_allclose(prep.to_euros(prep.target(train)), y, rtol=1e-5)
    # standardised: mean removed and divided by the standard deviation (DECISIONS.md, step-3 limit)
    z = np.asarray(prep.target(train))
    assert abs(z.mean()) < 1e-6 and z.std() == pytest.approx(1, abs=1e-6)


def test_validation_turnover_does_not_change_the_inputs(sales, prep):
    _, val = data.split(sales)
    shuffled = val.assign(Umsatz=val["Umsatz"].sample(frac=1, random_state=0).values)
    np.testing.assert_array_equal(prep.inputs(shuffled), prep.inputs(val))


# The network
def test_model_has_the_base_layers_and_fixed_training_normalisation(sales, prep):
    tf = pytest.importorskip("tensorflow")
    train, _ = data.split(sales)
    X = prep.inputs(train)
    nb.set_seed(0)
    model = nb.build_model(X)
    kinds = [type(layer).__name__ for layer in model.layers]
    assert kinds == ["Normalization", "Dense", "Dense", "Dense"]
    assert [layer.units for layer in model.layers[1:]] == [16, 16, 1]
    assert model.layers[1].activation.__name__ == "relu" and model.layers[3].activation.__name__ == "linear"
    inside = model.layers[0](X).numpy()
    assert np.allclose(inside.mean(axis=0), 0, atol=1e-3) and np.allclose(inside.std(axis=0), 1, atol=1e-2)
    assert (nb.BATCH_SIZE, nb.MAX_EPOCHS, nb.PATIENCE) == (32, 300, 20)


def test_same_seed_same_start_other_seed_other_start(sales, prep):
    pytest.importorskip("tensorflow")
    train, _ = data.split(sales)
    X = prep.inputs(train)
    def weights(seed):
        nb.set_seed(seed)
        return np.concatenate([w.ravel() for w in nb.build_model(X).get_weights()])
    np.testing.assert_array_equal(weights(0), weights(0))
    assert not np.array_equal(weights(0), weights(1))


# Run log and budget
def test_budget_of_15_runs_is_logged_and_kept():
    log = pd.read_csv(RUNS)
    assert sorted(log["run"].unique()) == list(range(1, 16))
    assert log["run"].nunique() <= 15


def test_final_runs_follow_the_early_stopping_rule():
    log = pd.read_csv(RUNS)
    final = log[log["step"] == "final"]
    assert sorted(final["seed"].unique()) == SEEDS
    for seed, run in final.groupby("seed"):
        config = json.loads(run["config"].iloc[0])
        assert config["early_stopping_patience"] == 20 and config["max_epochs"] == 300 and config["batch_size"] == 32
        assert config["first_layer"].startswith("Normalization")
        best = int(run.loc[run["val_loss"].idxmin(), "epoch"])
        last = int(run["epoch"].max())
        assert last == best + 20 or last == 300, f"seed {seed}: stopped at {last}, best {best}"


# Prediction file
def test_prediction_file_has_card_1_ids_and_average_column():
    p = pd.read_csv(PREDICTIONS)
    assert len(p) == 1841 and set(p["id"]) == set(pd.read_csv(CARD1)["id"])
    cols = [f"pred_seed{s}" for s in SEEDS]
    assert p[cols + ["prediction"]].notna().all().all()
    np.testing.assert_allclose(p["prediction"], p[cols].mean(axis=1))


def test_known_limit_forecasts_below_zero_are_the_recorded_one():
    """Known limit (card, option A): forecasts in euros can be below 0; on validation exactly one row."""
    p = pd.read_csv(PREDICTIONS)
    below = p[(p[[f"pred_seed{s}" for s in SEEDS]] <= 0).any(axis=1)]
    assert below["id"].tolist() == [1710306]


@pytest.mark.parametrize("seed", SEEDS)
def test_recorded_mape_reproduces(seed, sales):
    """Scored against the raw sales (independent of the card's own file)."""
    p = pd.read_csv(PREDICTIONS)[["id", f"pred_seed{seed}"]]
    _, val = data.split(sales)
    m = val.merge(p, on="id", how="left")
    assert len(m) == 1841 and m[f"pred_seed{seed}"].notna().all()
    m = m[m["Warengruppe"].isin(data.MAIN_GROUPS)]
    assert round(metrics.mape(m["Umsatz"], m[f"pred_seed{seed}"]), 2) == RECORDED_MAPE[seed]


@no_kaggle
def test_kaggle_submission_has_the_template_columns_and_ids():
    assert SUBMISSION.exists(), f"{SUBMISSION.name} not written yet: run the card 12 notebook"
    sub, sample = pd.read_csv(SUBMISSION), pd.read_csv(SAMPLE)
    assert list(sub.columns) == list(sample.columns)
    assert sub["id"].tolist() == sample["id"].tolist()
    assert sub["Umsatz"].notna().all()
    assert (sub["Umsatz"] <= 0).sum() <= 1        # known limit: one row (bread, 2018-10-03)
