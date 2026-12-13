import numpy as np

from ml.features.features import HORIZON

WEEK = 7
AVERAGE_DAYS = 28


def naive_week(qty: np.ndarray, start: int, horizon: int = HORIZON) -> np.ndarray:
    if start < WEEK or horizon > WEEK:
        raise ValueError("Для прогноза «как неделю назад» нужна целая неделя до первого дня.")
    return qty[start - WEEK : start - WEEK + horizon].astype(np.float64)


def moving_average(qty: np.ndarray, start: int, horizon: int = HORIZON) -> np.ndarray:
    if start < AVERAGE_DAYS:
        raise ValueError(f"Для скользящего среднего нужны {AVERAGE_DAYS} дней до первого дня.")
    mean = qty[start - AVERAGE_DAYS : start].mean(axis=0)
    return np.repeat(mean[np.newaxis, :], horizon, axis=0)
