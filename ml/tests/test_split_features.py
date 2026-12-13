import numpy as np
import pandas as pd
import pytest

from ml.dataset.calendar import easter_sunday, is_holiday, is_pre_holiday
from ml.features.features import (
    calendar_features,
    fit_scaler,
    make_inputs,
    make_windows,
    target_starts,
)
from ml.features.split import block_starts, split_days


def test_split_is_ordered_and_disjoint() -> None:
    split = split_days(637)
    assert (len(split.train), len(split.validation), len(split.test)) == (525, 56, 56)
    assert split.train.stop == split.validation.start
    assert split.validation.stop == split.test.start
    assert split.test.stop == 637


@pytest.mark.parametrize("window", [14, 28])
def test_train_windows_never_reach_validation(window: int) -> None:
    split = split_days(637)
    starts = target_starts(0, split.train.stop - 1, window)
    assert max(starts) + 7 - 1 == split.train.stop - 1
    assert min(starts) - window == 0
    held = target_starts(split.validation.start, split.validation.stop - 1, window)
    assert min(held) == split.validation.start
    assert max(held) + 6 == split.validation.stop - 1


def test_windows_read_only_the_past() -> None:
    scaled = np.arange(40, dtype=np.float32).reshape(-1, 1)
    calendar = np.zeros((47, 2), dtype=np.float32)
    inputs = make_inputs(scaled, calendar, [30], 14, lags=True)
    assert inputs.sales[0, :, 0].max() == 29
    assert inputs.sales.shape == (1, 14, 1)
    assert inputs.calendar_future.shape == (1, 7, 2)
    assert inputs.lags.shape == (1, 7, 1, 3)
    assert inputs.lags[0, :, 0, 0].tolist() == [23, 24, 25, 26, 27, 28, 29]
    assert inputs.lags[0, 0, 0, 2] == (23 + 16 + 9 + 2) / 4
    assert inputs.lags.max() < 30
    with pytest.raises(ValueError):
        make_inputs(scaled, calendar, [20], 14, lags=True)
    with pytest.raises(ValueError):
        make_windows(scaled, calendar, [35], 14, lags=False)


def test_test_blocks_cover_test_exactly() -> None:
    split = split_days(637)
    starts = block_starts(split.test)
    assert len(starts) == 8
    assert starts[0] == split.test.start
    assert starts[-1] + 7 == split.test.stop


def test_scaler_uses_train_rows_only() -> None:
    qty = np.concatenate([np.tile([[1.0], [3.0]], (5, 1)), np.full((10, 1), 1000.0)])
    scaler = fit_scaler(qty, 10, log=False)
    assert scaler.mean.tolist() == [2.0]
    assert scaler.std.tolist() == [1.0]
    changed = qty.copy()
    changed[10:] = -5.0
    assert fit_scaler(changed, 10, log=False).mean.tolist() == [2.0]
    log_scaler = fit_scaler(qty, 10, log=True)
    restored = log_scaler.inverse(log_scaler.transform(qty[:4]).astype(np.float64))
    assert restored == pytest.approx(qty[:4], rel=1e-5)


def test_french_calendar() -> None:
    assert easter_sunday(2021).isoformat() == "2021-04-04"
    assert easter_sunday(2022).isoformat() == "2022-04-17"
    days = pd.to_datetime(["2022-04-18", "2022-07-13", "2022-07-14", "2022-05-26"])
    assert [is_holiday(day.date()) for day in days] == [True, False, True, True]
    assert is_pre_holiday(days[1].date())
    features = calendar_features(days, np.array([False, False, True, False]))
    assert features.shape == (4, 12)
    assert features[:, :7].sum(axis=1).tolist() == [1, 1, 1, 1]
    assert features[:, -1].tolist() == [0, 0, 1, 0]
