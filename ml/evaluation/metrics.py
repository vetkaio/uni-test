import numpy as np


def mae(actual: np.ndarray, predicted: np.ndarray) -> float:
    return float(np.mean(np.abs(actual - predicted)))


def rmse(actual: np.ndarray, predicted: np.ndarray) -> float:
    return float(np.sqrt(np.mean((actual - predicted) ** 2)))


def wape(actual: np.ndarray, predicted: np.ndarray) -> float:
    total = float(np.sum(np.abs(actual)))
    if total == 0:
        raise ValueError("WAPE не определён: в периоде нет ни одной продажи.")
    return float(np.sum(np.abs(actual - predicted))) / total


def weekly_wape(actual_blocks: np.ndarray, predicted_blocks: np.ndarray) -> float:
    return wape(actual_blocks.sum(axis=1), predicted_blocks.sum(axis=1))


def scores(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    return {
        "mae": round(mae(actual, predicted), 3),
        "rmse": round(rmse(actual, predicted), 3),
        "wape": round(wape(actual, predicted), 4),
    }
