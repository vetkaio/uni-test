import time

import numpy as np
import pandas as pd
import torch

from ml.evaluation.analysis import errors_by
from ml.evaluation.backtest import backtest_days, backtest_frame, run_backtest
from ml.evaluation.predict import forecast_frame
from ml.features.features import HORIZON, calendar_features
from ml.features.loading import SalesData, load_sales
from ml.features.split import Split, block_starts, split_days
from ml.model.checkpoint import save_checkpoint
from ml.model.fit import train_on
from ml.model.network import predict
from ml.reporting import plots_data, plots_models
from ml.reporting.artifacts import publish, staging, write_csv, write_json
from ml.reporting.report import (
    FinalModel,
    history_frame,
    iso,
    metrics_payload,
    model_metrics,
    model_params,
    runs_table,
)
from ml.training.improve import accepted, improve, improve_again, improve_third
from ml.training.search import GRID, RunResult, best_run, run_search


def caption(result: RunResult) -> str:
    spec = result.spec
    calendar = "да" if spec.calendar else "нет"
    log = "да" if spec.log_target else "нет"
    return (
        f"окно {spec.window}, слоёв {spec.layers}, размер {spec.hidden}, "
        f"шаг {spec.learning_rate:g}, календарь {calendar}, логарифм {log}"
    )


def report_run(result: RunResult) -> None:
    print(
        f"Запуск {result.run}: {caption(result)}; эпох {result.fit.epochs}, "
        f"MAE на проверке {result.val_mae:.3f}, WAPE {100 * result.val_wape:.1f} %",
        flush=True,
    )


def finalize(
    key: str,
    title: str,
    change: str,
    run: RunResult,
    data: SalesData,
    calendar: np.ndarray,
    split: Split,
) -> FinalModel:
    trained = train_on(run.spec, run.epochs, data.qty, calendar, split.validation.stop)
    starts = block_starts(split.test)
    backtest = run_backtest(
        data.qty, starts, lambda blocks: predict(trained, data.qty, calendar, blocks)
    )
    errors = errors_by(
        backtest.actual, backtest.forecasts["gru"], starts, data.days, data.codes, data.closed
    )
    return FinalModel(key, title, change, run, trained, backtest, errors)


def picks(categories: list[str]) -> list[int]:
    first: dict[str, int] = {}
    for index, category in enumerate(categories):
        first.setdefault(category, index)
    return list(first.values())[:6]


def flat(blocks: np.ndarray) -> np.ndarray:
    return blocks.reshape(-1, blocks.shape[-1])


def main() -> None:
    started = time.monotonic()
    torch.use_deterministic_algorithms(True)
    data = load_sales()
    split = split_days(len(data.days))
    calendar = calendar_features(data.days, data.closed)
    print(f"Данные: {len(data.codes)} товаров, {len(data.days)} дней. Сетка: {len(GRID)} запусков.")
    results = run_search(data.qty, calendar, split, report_run)
    base = best_run(results)
    print(f"Модель 1 — запуск {base.run}: {caption(base)}.", flush=True)
    attempts = improve(base, data.qty, calendar, split, report_run)
    second = accepted(attempts)
    first_final = finalize(
        "model1", "Модель 1: GRU по окну продаж", "исходная модель", base, data, calendar, split
    )
    second_final = finalize(
        "model2",
        "Модель 2: GRU с календарём",
        second.change.title,
        second.result,
        data,
        calendar,
        split,
    )
    finals = [first_final, second_final]
    model2_run = second.result if second.result.val_mae < base.val_mae else base
    attempts_again = improve_again(model2_run, data.qty, calendar, split, report_run)
    third = accepted(attempts_again)
    if third.better:
        finals.append(
            finalize(
                "model3",
                "Модель 3: GRU с календарём, второе улучшение",
                third.change.title,
                third.result,
                data,
                calendar,
                split,
            )
        )
    model3_run = third.result if third.better else model2_run
    attempts_third = improve_third(model3_run, data.qty, calendar, split, report_run)
    fourth = accepted(attempts_third)
    if fourth.better:
        finals.append(
            finalize(
                "model4",
                "Модель 4: третье улучшение",
                fourth.change.title,
                fourth.result,
                data,
                calendar,
                split,
            )
        )
    better = min(finals, key=lambda final: final.run.val_mae)
    attempt_sets = {
        "model1": [],
        "model2": attempts,
        "model3": attempts_again,
        "model4": attempts_third,
    }
    runs = runs_table(results, base)
    with staging() as folder:
        for final in finals:
            save_checkpoint(
                folder / f"{final.key}.pt",
                final.trained,
                final.run.epochs,
                data.codes,
                iso(data.days[split.validation.stop - 1]),
            )
            write_csv(folder / final.key / "history.csv", history_frame(final.run))
            write_csv(folder / final.key / "errors_product.csv", final.errors["product"])
            write_json(folder / final.key / "metrics.json", model_metrics(final))
            write_json(
                folder / final.key / "params.json",
                model_params(final, data, split, attempt_sets[final.key]),
            )
        if not third.better:
            write_json(
                folder / "improvement2.json",
                {
                    "accepted": False,
                    "attempts": model_params(second_final, data, split, attempts_again)["attempts"],
                },
            )
        if not fourth.better:
            write_json(
                folder / "improvement3.json",
                {
                    "accepted": False,
                    "attempts": model_params(second_final, data, split, attempts_third)["attempts"],
                },
            )
        write_csv(folder / "runs.csv", pd.DataFrame(runs))
        write_csv(folder / "backtest.csv", backtest_frame(better.backtest, data.days, data.codes))
        closed_ahead = np.zeros(HORIZON, dtype=bool)
        write_csv(folder / "forecast.csv", forecast_frame(better.trained, data, closed_ahead))
        plots = folder / "plots"
        plots_data.sales_overview(data, plots / "sales_overview.png")
        plots_data.data_overview(data, plots / "data_overview.png")
        plots_models.learning_curves(
            [
                (
                    final.title,
                    final.run.fit.train_loss,
                    final.run.fit.val_loss,
                    final.run.fit.epochs,
                )
                for final in finals
            ],
            plots / "learning_curve.png",
        )
        plots_models.forecast_vs_actual(
            backtest_days(better.backtest, data.days),
            flat(better.backtest.actual),
            {name: flat(values) for name, values in better.backtest.forecasts.items()},
            data.names,
            picks(data.categories),
            plots / "forecast_vs_actual.png",
        )
        payload = metrics_payload(data, split, better, finals, runs)
        rows = [
            *(
                (final.key, f"Модель {index}", final.test["mae"], final.test["wape"])
                for index, final in enumerate(finals, start=1)
            ),
            *(
                (str(score["name"]), str(score["title"]), float(score["mae"]), float(score["wape"]))
                for score in payload["scores"][1:]
            ),
        ]
        plots_models.model_comparison(rows, plots / "model_comparison.png")
        plots_models.before_after([final.errors for final in finals], plots / "before_after.png")
        write_json(folder / "metrics.json", payload)
        publish(folder)
    for final in finals:
        test = final.test
        print(
            f"{final.title}: проверка MAE {final.run.val_mae:.3f}; тест MAE {test['mae']}, "
            f"RMSE {test['rmse']}, WAPE {100 * test['wape']:.2f} %"
        )
    for score in payload["scores"][1:]:
        print(f"{score['title']}: MAE {score['mae']}, RMSE {score['rmse']}, WAPE {score['wape']}")
    print(f"Лучшая по проверке: {better.key}.pt; точность {payload['accuracy_percent']} %.")
    print(f"Готово за {time.monotonic() - started:.0f} с.")


if __name__ == "__main__":
    main()
