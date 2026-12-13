from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from ml.evaluation.metrics import mae, wape
from ml.features.features import HORIZON, fit_scaler, history, make_windows, target_starts
from ml.features.split import Split, block_starts
from ml.model.fit import MAX_EPOCHS, FitResult, fit_model, member_seed
from ml.model.network import ModelSpec, Trained, predict

GRID: tuple[ModelSpec, ...] = tuple(
    ModelSpec(window, layers, hidden, rate, calendar=False, log_target=False)
    for window in (14, 28)
    for layers in (1, 2)
    for hidden in (32, 64)
    for rate in (1e-3, 3e-3)
)


@dataclass(frozen=True)
class RunResult:
    run: int
    spec: ModelSpec
    members: tuple[FitResult, ...]
    val_mae: float
    val_wape: float
    val_predicted: np.ndarray

    @property
    def fit(self) -> FitResult:
        return self.members[0]

    @property
    def epochs(self) -> tuple[int, ...]:
        return tuple(member.epochs for member in self.members)


def run_spec(
    run: int, spec: ModelSpec, qty: np.ndarray, calendar: np.ndarray, split: Split
) -> RunResult:
    scaler = fit_scaler(qty, split.train.stop, spec.log_target)
    known = qty[: split.validation.stop]
    scaled = scaler.transform(known)
    window = spec.window
    span = history(window, spec.lags)
    train_starts = target_starts(0, split.train.stop - 1, span)
    held_starts = target_starts(split.validation.start, split.validation.stop - 1, span)
    train = make_windows(scaled, calendar, train_starts, window, spec.lags)
    held = make_windows(scaled, calendar, held_starts, window, spec.lags)
    width = calendar.shape[1]
    members = tuple(
        fit_model(spec, train, held, MAX_EPOCHS, qty.shape[1], width, member_seed(member))
        for member in range(spec.members)
    )
    blocks = block_starts(split.validation)
    actual = np.stack([qty[start : start + HORIZON] for start in blocks])
    trained = Trained(tuple(member.model for member in members), scaler, spec)
    predicted = predict(trained, known, calendar, blocks)
    return RunResult(run, spec, members, mae(actual, predicted), wape(actual, predicted), predicted)


def run_search(
    qty: np.ndarray, calendar: np.ndarray, split: Split, report: Callable[[RunResult], None]
) -> list[RunResult]:
    results = []
    for run, spec in enumerate(GRID, start=1):
        result = run_spec(run, spec, qty, calendar, split)
        report(result)
        results.append(result)
    return results


def best_run(results: list[RunResult]) -> RunResult:
    return min(results, key=lambda result: result.val_mae)
