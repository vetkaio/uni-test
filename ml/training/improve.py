from collections.abc import Callable
from dataclasses import dataclass, replace

import numpy as np

from ml.features.split import Split
from ml.model.network import ModelSpec
from ml.training.search import RunResult, run_spec


@dataclass(frozen=True)
class Change:
    title: str
    apply: Callable[[ModelSpec], ModelSpec]


CHANGES: tuple[Change, ...] = (
    Change(
        "календарь дней окна и 7 целевых дней: день недели, сезон, праздник, закрытие",
        lambda spec: replace(spec, calendar=True),
    ),
    Change(
        "календарь плюс логарифм продаж log(1+x) перед масштабированием",
        lambda spec: replace(spec, calendar=True, log_target=True),
    ),
)


@dataclass(frozen=True)
class Attempt:
    change: Change
    result: RunResult
    better: bool


def improve(
    base: RunResult,
    qty: np.ndarray,
    calendar: np.ndarray,
    split: Split,
    report: Callable[[RunResult], None],
) -> list[Attempt]:
    attempts: list[Attempt] = []
    for offset, change in enumerate(CHANGES, start=1):
        result = run_spec(100 + offset, change.apply(base.spec), qty, calendar, split)
        report(result)
        attempts.append(Attempt(change, result, result.val_mae < base.val_mae))
        if attempts[-1].better:
            break
    return attempts


def accepted(attempts: list[Attempt]) -> Attempt:
    return min(attempts, key=lambda attempt: attempt.result.val_mae)


SECOND_ROUND: tuple[Change, ...] = (
    Change("потеря L1 вместо MSE", lambda spec: replace(spec, loss="l1")),
    Change(
        "логарифм продаж log(1+x), обратно через exp(x)−1",
        lambda spec: replace(spec, log_target=True),
    ),
    Change(
        "среднее прогнозов 5 сетей с разными фиксированными зёрнами",
        lambda spec: replace(spec, members=5),
    ),
)


def combine(changes: list[Change]) -> Change:
    def apply(spec: ModelSpec) -> ModelSpec:
        for change in changes:
            spec = change.apply(spec)
        return spec

    return Change(" + ".join(change.title for change in changes), apply)


def improve_again(
    base: RunResult,
    qty: np.ndarray,
    calendar: np.ndarray,
    split: Split,
    report: Callable[[RunResult], None],
) -> list[Attempt]:
    attempts: list[Attempt] = []
    for offset, change in enumerate(SECOND_ROUND, start=1):
        result = run_spec(200 + offset, change.apply(base.spec), qty, calendar, split)
        report(result)
        attempts.append(Attempt(change, result, result.val_mae < base.val_mae))
    helped = [attempt.change for attempt in attempts if attempt.better]
    if len(helped) > 1:
        change = combine(helped)
        result = run_spec(
            200 + len(SECOND_ROUND) + 1, change.apply(base.spec), qty, calendar, split
        )
        report(result)
        attempts.append(Attempt(change, result, result.val_mae < base.val_mae))
    return attempts


THIRD_ROUND: tuple[Change, ...] = (
    Change(
        "общая сеть по одному товару: окно товара, календарь и вектор товара",
        lambda spec: replace(spec, per_series=True),
    ),
    Change(
        "продажи 7 и 14 дней назад и среднее 4 таких же дней недели",
        lambda spec: replace(spec, lags=True),
    ),
    Change(
        "регуляризация: dropout 0,2, затухание весов 1e-4, размер 16, шаг 0,001, терпение 20",
        lambda spec: replace(
            spec, dropout=0.2, weight_decay=1e-4, hidden=16, learning_rate=1e-3, patience=20
        ),
    ),
)


def improve_third(
    base: RunResult,
    qty: np.ndarray,
    calendar: np.ndarray,
    split: Split,
    report: Callable[[RunResult], None],
) -> list[Attempt]:
    single = replace(base.spec, members=1)
    attempts: list[Attempt] = []
    for offset, change in enumerate(THIRD_ROUND, start=1):
        result = run_spec(300 + offset, change.apply(single), qty, calendar, split)
        report(result)
        attempts.append(Attempt(change, result, result.val_mae < base.val_mae))
    best = min(attempts, key=lambda attempt: attempt.result.val_mae).change
    averaged = combine(
        [
            best,
            Change(
                "среднее 5 сетей с фиксированными зёрнами", lambda spec: replace(spec, members=5)
            ),
        ]
    )
    result = run_spec(300 + len(THIRD_ROUND) + 1, averaged.apply(single), qty, calendar, split)
    report(result)
    attempts.append(Attempt(averaged, result, result.val_mae < base.val_mae))
    return attempts
