from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ml.dataset.calendar import holiday_flags

HORIZON = 7


def calendar_features(days: pd.DatetimeIndex, closed: np.ndarray) -> np.ndarray:
    weekday = np.eye(7)[days.day_of_week.to_numpy()]
    angle = 2 * np.pi * (days.day_of_year.to_numpy() - 1) / 365.25
    holiday, pre_holiday = holiday_flags(days)
    columns = [weekday, np.sin(angle), np.cos(angle), holiday, pre_holiday, closed]
    return np.column_stack(columns).astype(np.float32)


@dataclass(frozen=True)
class Scaler:
    mean: np.ndarray
    std: np.ndarray
    log: bool

    def transform(self, values: np.ndarray) -> np.ndarray:
        base = np.log1p(values) if self.log else values
        return ((base - self.mean) / self.std).astype(np.float32)

    def inverse(self, values: np.ndarray) -> np.ndarray:
        base = values * self.std + self.mean
        return np.expm1(base) if self.log else base


def fit_scaler(qty: np.ndarray, end: int, log: bool) -> Scaler:
    part = np.log1p(qty[:end]) if log else qty[:end]
    std = part.std(axis=0)
    if bool(np.any(std == 0)):
        raise ValueError("Продажи товара не меняются в обучающем периоде: масштабировать нечего.")
    return Scaler(mean=part.mean(axis=0), std=std, log=log)


def history(window: int, lags: bool) -> int:
    return max(window, LAG_HISTORY) if lags else window


def target_starts(first: int, last: int, window: int, horizon: int = HORIZON) -> list[int]:
    return list(range(max(first, window), last - horizon + 2))


LAG_FEATURES = 3
LAG_HISTORY = 28


@dataclass(frozen=True)
class Inputs:
    sales: np.ndarray
    calendar_past: np.ndarray
    calendar_future: np.ndarray
    lags: np.ndarray

    def take(self, rows: np.ndarray) -> "Inputs":
        return Inputs(
            self.sales[rows], self.calendar_past[rows], self.calendar_future[rows], self.lags[rows]
        )


@dataclass(frozen=True)
class Windows:
    inputs: Inputs
    target: np.ndarray


def lag_block(scaled: np.ndarray, start: int, horizon: int) -> np.ndarray:
    rows = []
    for step in range(horizon):
        day = start + step
        same_weekdays = scaled[[day - 7, day - 14, day - 21, day - 28]]
        rows.append(np.stack([scaled[day - 7], scaled[day - 14], same_weekdays.mean(axis=0)], 1))
    return np.stack(rows)


def make_inputs(
    scaled: np.ndarray,
    calendar: np.ndarray,
    starts: Sequence[int],
    window: int,
    lags: bool,
    horizon: int = HORIZON,
) -> Inputs:
    for start in starts:
        if start < history(window, lags) or start > len(scaled) or start + horizon > len(calendar):
            raise ValueError(f"Окно с днём {start} выходит за пределы данных.")
    n_items = scaled.shape[1]
    lag_values = (
        np.stack([lag_block(scaled, start, horizon) for start in starts])
        if lags
        else np.zeros((len(starts), horizon, n_items, 0))
    )
    return Inputs(
        sales=np.stack([scaled[start - window : start] for start in starts]).astype(np.float32),
        calendar_past=np.stack([calendar[start - window : start] for start in starts]).astype(
            np.float32
        ),
        calendar_future=np.stack([calendar[start : start + horizon] for start in starts]).astype(
            np.float32
        ),
        lags=lag_values.astype(np.float32),
    )


def make_windows(
    scaled: np.ndarray,
    calendar: np.ndarray,
    starts: Sequence[int],
    window: int,
    lags: bool,
    horizon: int = HORIZON,
) -> Windows:
    if any(start + horizon > len(scaled) for start in starts):
        raise ValueError("Цель окна выходит за последний известный день.")
    inputs = make_inputs(scaled, calendar, starts, window, lags, horizon)
    target = np.stack([scaled[start : start + horizon] for start in starts]).astype(np.float32)
    return Windows(inputs=inputs, target=target)
