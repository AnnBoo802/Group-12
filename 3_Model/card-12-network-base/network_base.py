"""Card 12: base network for the tuning cards (issues/12-network-base.md).

Change after debug attempt 1 (DECISIONS.md 2026-12-19): the first layer is a Normalization layer with
the training rows' mean and standard deviation, fixed, instead of BatchNormalization (which normalised
our sparse 0/1 inputs differently in training and forecasting).

The course's reference network otherwise: two hidden layers of 16 neurons with ReLU,
one output neuron without activation; loss MSE, optimizer Adam, batch size 32; at most 300 epochs with
early stopping on the validation loss (patience 20, best weights kept).

Inputs: card 10 A's 113 calendar inputs from the shared pipeline (bakery/calendar_regression.py,
trend frozen at the last training day), unscaled: the Normalization layer normalises them inside
the model. Target: sales in euros, standardised with the mean and standard deviation of the training
rows; predictions are scaled back to euros.

This file is the card's own code. It imports only the shared pipeline in bakery/, never another card's
folder, so its result stays the same whatever the next card changes. TensorFlow is imported only inside
the functions that need it.
"""

import random
from dataclasses import dataclass

import numpy as np
import pandas as pd

from bakery import calendar_regression as cr
from bakery.data import TRAIN_END, TRAIN_START

HIDDEN = (16, 16)
BATCH_SIZE = 32
MAX_EPOCHS = 300
PATIENCE = 20
LEARNING_RATE = 1e-3          # Keras' default for Adam
SEEDS = (0, 1, 2)


@dataclass
class Prepared:
    """Card 10 A's input design and the target scaling, both fitted on training rows only."""
    design_model: cr.CalendarRegression
    y_mean: float
    y_std: float

    @property
    def columns(self) -> list[str]:
        return list(self.design_model.columns)

    def inputs(self, rows: pd.DataFrame) -> np.ndarray:
        """Card 10 A's design matrix, unscaled (the Normalization layer normalises inside the model)."""
        return self.design_model.design(rows).to_numpy(np.float32)

    def target(self, rows: pd.DataFrame) -> np.ndarray:
        """Sales in euros, standardised with the training mean and standard deviation."""
        return ((rows["Umsatz"].to_numpy(float) - self.y_mean) / self.y_std).astype(np.float32)

    def to_euros(self, scaled: np.ndarray) -> np.ndarray:
        """Network output back to euros."""
        return np.asarray(scaled, float).ravel() * self.y_std + self.y_mean


def prepare(train: pd.DataFrame, kiel_week: pd.DatetimeIndex) -> Prepared:
    """Fit card 10 A's design and the target scaling on training rows only (refuses other rows)."""
    outside = ~train["Datum"].between(TRAIN_START, TRAIN_END)
    if outside.any():
        raise ValueError(f"prepare() got {outside.sum()} rows outside the training years: training data only.")
    design_model = cr.CalendarRegression(kiel_week, open_holiday_by_group=True, trend="frozen").fit(train)
    y = train["Umsatz"].to_numpy(float)
    return Prepared(design_model, float(y.mean()), float(y.std(ddof=0)))


def set_seed(seed: int) -> None:
    """One seed for Python, NumPy and TensorFlow, with deterministic TensorFlow operations."""
    import tensorflow as tf
    random.seed(seed)
    np.random.seed(seed)
    tf.keras.utils.set_random_seed(seed)
    tf.config.experimental.enable_op_determinism()


def build_model(X_train: np.ndarray, hidden: tuple[int, ...] = HIDDEN, learning_rate: float = LEARNING_RATE,
                batch_norm: bool = False):
    """Normalization (fixed, adapted on the training inputs) → Dense(16, relu) → Dense(16, relu) → Dense(1); MSE, Adam.

    `X_train` must be the training rows' inputs: the Normalization layer takes its mean and standard
    deviation from them once and keeps them fixed (DECISIONS.md 2026-12-19). `batch_norm=True` rebuilds
    attempt 1 (the course's BatchNormalization layer), which failed on our sparse 0/1 inputs.
    """
    import tensorflow as tf
    if batch_norm:
        first = tf.keras.layers.BatchNormalization()
    else:
        first = tf.keras.layers.Normalization()
        first.adapt(X_train)
    layers = [tf.keras.Input(shape=(X_train.shape[1],)), first]
    layers += [tf.keras.layers.Dense(units, activation="relu") for units in hidden]
    layers.append(tf.keras.layers.Dense(1))
    model = tf.keras.Sequential(layers)
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate), loss="mse")
    return model


def early_stopping():
    """Stop when the validation loss has not improved for PATIENCE epochs; keep the best weights."""
    import tensorflow as tf
    return tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=PATIENCE, restore_best_weights=True)
