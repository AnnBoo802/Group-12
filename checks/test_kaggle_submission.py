"""Checks on the Kaggle prediction file of the seasonal baseline (card 1, step 7; analysis plan checkpoint 5).

The Kaggle files are not in the repository (competition rules, DECISIONS.md 2026-12-06). Each team member
downloads them into data/kaggle/. Without data/kaggle/test.csv these checks are skipped with a message.
The submission is written by 2_BaselineModel/seasonal_baseline.ipynb into data/kaggle/ (gitignored).
"""

from pathlib import Path

import pandas as pd
import pytest

from bakery import data

KAGGLE = Path(__file__).resolve().parents[1] / "data" / "kaggle"
TEST, SAMPLE = KAGGLE / "test.csv", KAGGLE / "sample_submission.csv"
SUBMISSION = KAGGLE / "submission_seasonal_baseline.csv"

pytestmark = pytest.mark.skipif(not TEST.exists() or not SAMPLE.exists(),
                                reason="data/kaggle/test.csv or sample_submission.csv missing: download them from the Kaggle Data tab")


@pytest.fixture(scope="module")
def test_rows():
    return pd.read_csv(TEST, parse_dates=["Datum"])


@pytest.fixture(scope="module")
def sample():
    return pd.read_csv(SAMPLE)


@pytest.fixture(scope="module")
def submission():
    assert SUBMISSION.exists(), f"{SUBMISSION.name} not written yet: run 2_BaselineModel/seasonal_baseline.ipynb"
    return pd.read_csv(SUBMISSION)


# The test file itself, against the dataset documentation (ID = YYMMDD + product group; test year 2018-08-01 – 2019-07-31)
def test_test_ids_encode_date_and_group(test_rows):
    expected = test_rows["Datum"].dt.strftime("%y%m%d") + test_rows["Warengruppe"].astype(str)
    assert (test_rows["id"].astype(str) == expected).all()
    assert test_rows["id"].is_unique


def test_test_rows_lie_in_the_test_year_after_validation(test_rows):
    assert test_rows["Datum"].min() > data.VAL_END
    assert test_rows["Datum"].between("2018-08-01", "2019-07-31").all()


# The submission, against the sample submission (the template Kaggle expects)
def test_submission_has_the_template_columns_and_ids(submission, sample):
    assert list(submission.columns) == list(sample.columns)          # id, Umsatz
    assert submission["id"].tolist() == sample["id"].tolist()        # same IDs, same order, none missing or extra


def test_submission_values_are_plausible(submission):
    assert submission["Umsatz"].notna().all()
    assert (submission["Umsatz"] > 0).all()


def test_submission_uses_the_training_years_only(submission, test_rows, sales):
    """Recompute a few predictions by hand from training rows only: the file must match exactly.
    If validation-year sales had been used, these values would differ."""
    train = sales[sales["Datum"].between(data.TRAIN_START, data.TRAIN_END)]
    by_id = submission.set_index("id")["Umsatz"]
    for _, row in test_rows.sample(20, random_state=2026).iterrows():
        same = train[(train["Warengruppe"] == row["Warengruppe"])
                     & (train["Datum"].dt.dayofweek == row["Datum"].dayofweek)
                     & (train["Datum"].dt.month == row["Datum"].month)]
        assert by_id[row["id"]] == pytest.approx(same["Umsatz"].mean())
