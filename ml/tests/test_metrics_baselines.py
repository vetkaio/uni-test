import math

import numpy as np
import pytest

from ml.evaluation.baselines import moving_average, naive_week
from ml.evaluation.metrics import mae, rmse, scores, wape, weekly_wape


def test_metrics_on_hand_numbers() -> None:
    actual = np.array([[2.0, 4.0], [6.0, 0.0]])
    predicted = np.array([[3.0, 4.0], [4.0, 1.0]])
    assert mae(actual, predicted) == 1.0
    assert rmse(actual, predicted) == pytest.approx(math.sqrt(1.5))
    assert wape(actual, predicted) == pytest.approx(4 / 12)
    assert scores(actual, predicted) == {"mae": 1.0, "rmse": 1.225, "wape": 0.3333}


def test_wape_refuses_empty_period() -> None:
    with pytest.raises(ValueError):
        wape(np.zeros((2, 2)), np.ones((2, 2)))


def test_baselines_on_tiny_series() -> None:
    qty = np.arange(1.0, 36.0).reshape(-1, 1)
    assert naive_week(qty, 28).ravel().tolist() == [22, 23, 24, 25, 26, 27, 28]
    assert moving_average(qty, 28).ravel().tolist() == [14.5] * 7
    with pytest.raises(ValueError):
        moving_average(qty, 27)
    with pytest.raises(ValueError):
        naive_week(qty, 6)


def test_weekly_wape_sums_each_block() -> None:
    actual = np.array([[[2.0], [4.0]], [[1.0], [1.0]]])
    predicted = np.array([[[4.0], [2.0]], [[2.0], [2.0]]])
    assert wape(actual, predicted) == pytest.approx(6 / 8)
    assert weekly_wape(actual, predicted) == pytest.approx(2 / 8)
