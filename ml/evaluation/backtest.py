from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ml.evaluation.baselines import moving_average, naive_week
from ml.evaluation.metrics import scores
from ml.features.features import HORIZON

MODEL_TITLES: dict[str, str] = {
    "gru": "Нейросеть GRU",
    "naive_week": "Как неделю назад",
    "moving_average": "Скользящее среднее",
}


@dataclass(frozen=True)
class Backtest:
    starts: list[int]
    actual: np.ndarray
    forecasts: dict[str, np.ndarray]


def run_backtest(
    qty: np.ndarray, starts: list[int], gru: Callable[[list[int]], np.ndarray]
) -> Backtest:
    actual = np.stack([qty[start : start + HORIZON] for start in starts])
    forecasts = {
        "gru": gru(starts),
        "naive_week": np.stack([naive_week(qty, start) for start in starts]),
        "moving_average": np.round(np.stack([moving_average(qty, start) for start in starts]), 2),
    }
    return Backtest(starts=starts, actual=actual, forecasts=forecasts)


def model_scores(backtest: Backtest) -> list[dict[str, str | float]]:
    return [
        {"name": name, "title": MODEL_TITLES[name], **scores(backtest.actual, forecast)}
        for name, forecast in backtest.forecasts.items()
    ]


def backtest_days(backtest: Backtest, days: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(
        [days[start + step] for start in backtest.starts for step in range(HORIZON)]
    )


def backtest_frame(backtest: Backtest, days: pd.DatetimeIndex, codes: list[str]) -> pd.DataFrame:
    covered = backtest_days(backtest, days)
    return pd.DataFrame(
        {
            "day": np.repeat(covered.strftime("%Y-%m-%d").to_numpy(), len(codes)),
            "code": np.tile(codes, len(covered)),
            "actual": backtest.actual.reshape(-1).astype(np.int64),
            **{name: forecast.reshape(-1) for name, forecast in backtest.forecasts.items()},
        }
    )
