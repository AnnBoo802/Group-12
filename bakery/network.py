"""Card 11: neural network on card 10 A's inputs (issues/11-neural-network.md).

Inputs are exactly card 10 A's design matrix (calendar regression with the trend frozen at the last
training day). Preprocessing statistics come from the training rows only:
- the trend column is standardised (mean and standard deviation of the training rows); 0/1 columns stay 0/1;
- the target is log(turnover), standardised with the training mean and standard deviation.
Forecast = exp(scaled-back output), so it is always above 0.

TensorFlow is imported only inside the functions that need it, so the data preparation can be
used and checked without TensorFlow.
"""

import random
from dataclasses import dataclass

import numpy as np
import pandas as pd

from bakery import calendar_regression as cr
from bakery.data import TRAIN_END, TRAIN_START

SCALED_COLUMNS = ["trend_years"]


@dataclass
class Prepared:
    """Fitted preprocessing: the card 10 A design, which columns are scaled, and the training statistics."""
    design_model: cr.CalendarRegression
    x_mean: pd.Series
    x_std: pd.Series
    y_mean: float
    y_std: float

    @property
    def columns(self) -> list[str]:
        return list(self.design_model.columns)

    def inputs(self, rows: pd.DataFrame) -> np.ndarray:
        """Network inputs for `rows`: card 10 A's design matrix, trend column standardised."""
        X = self.design_model.design(rows).astype(float).copy()
        X[SCALED_COLUMNS] = (X[SCALED_COLUMNS] - self.x_mean) / self.x_std
        return X.to_numpy(np.float32)

    def target(self, rows: pd.DataFrame) -> np.ndarray:
        """Standardised log(turnover)."""
        return ((np.log(rows["Umsatz"].to_numpy(float)) - self.y_mean) / self.y_std).astype(np.float32)

    def to_turnover(self, scaled: np.ndarray) -> np.ndarray:
        """From the network's standardised log output back to turnover (always above 0)."""
        return np.exp(np.asarray(scaled, float).ravel() * self.y_std + self.y_mean)


def prepare(train: pd.DataFrame, kiel_week: pd.DatetimeIndex) -> Prepared:
    """Fit the card 10 A design and the scaling statistics on training rows only (refuses other rows)."""
    outside = ~train["Datum"].between(TRAIN_START, TRAIN_END)
    if outside.any():
        raise ValueError(f"prepare() got {outside.sum()} rows outside the training years: training data only.")
    design_model = cr.CalendarRegression(kiel_week, open_holiday_by_group=True, trend="frozen").fit(train)
    X = design_model.design(train).astype(float)
    log_y = np.log(train["Umsatz"].to_numpy(float))
    return Prepared(design_model, X[SCALED_COLUMNS].mean(), X[SCALED_COLUMNS].std(ddof=0),
                    float(log_y.mean()), float(log_y.std(ddof=0)))


def set_seed(seed: int) -> None:
    """One seed for Python, NumPy and TensorFlow, with deterministic TensorFlow operations."""
    import tensorflow as tf
    random.seed(seed)
    np.random.seed(seed)
    tf.keras.utils.set_random_seed(seed)
    tf.config.experimental.enable_op_determinism()


def build_model(n_inputs: int, hidden: tuple[int, ...] = (64, 32), learning_rate: float = 1e-3,
                dropout: float = 0.0):
    """Dense network: hidden ReLU layers → one linear output, Adam, mean squared error."""
    import tensorflow as tf
    layers = [tf.keras.Input(shape=(n_inputs,))]
    for units in hidden:
        layers.append(tf.keras.layers.Dense(units, activation="relu"))
        if dropout:
            layers.append(tf.keras.layers.Dropout(dropout))
    layers.append(tf.keras.layers.Dense(1))
    model = tf.keras.Sequential(layers)
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate), loss="mse")
    return model
