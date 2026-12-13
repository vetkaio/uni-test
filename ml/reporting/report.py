from dataclasses import dataclass

import pandas as pd

from ml.evaluation.backtest import Backtest
from ml.evaluation.metrics import scores, weekly_wape
from ml.features.loading import SalesData
from ml.features.split import Split
from ml.model.network import Trained
from ml.training.improve import Attempt
from ml.training.search import RunResult


@dataclass(frozen=True)
class FinalModel:
    key: str
    title: str
    change: str
    run: RunResult
    trained: Trained
    backtest: Backtest
    errors: dict[str, pd.DataFrame]

    @property
    def test(self) -> dict[str, float]:
        actual, forecast = self.backtest.actual, self.backtest.forecasts["gru"]
        return {**scores(actual, forecast), "weekly_wape": round(weekly_wape(actual, forecast), 4)}


def iso(day: pd.Timestamp) -> str:
    return day.strftime("%Y-%m-%d")


def period(days: pd.DatetimeIndex, part: range) -> list[str]:
    return [iso(days[part.start]), iso(days[part.stop - 1])]


def runs_table(results: list[RunResult], chosen: RunResult) -> list[dict[str, int | float | bool]]:
    return [
        {
            "run": result.run,
            "window": result.spec.window,
            "layers": result.spec.layers,
            "hidden": result.spec.hidden,
            "learning_rate": result.spec.learning_rate,
            "epochs": result.fit.epochs,
            "val_mae": round(result.val_mae, 3),
            "val_wape": round(result.val_wape, 4),
            "chosen": result.run == chosen.run,
        }
        for result in results
    ]


def history_frame(run: RunResult) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "epoch": range(1, len(run.fit.train_loss) + 1),
            "train_loss": run.fit.train_loss,
            "val_loss": run.fit.val_loss,
        }
    )


def model_metrics(final: FinalModel) -> dict[str, object]:
    return {
        "validation": {"mae": round(final.run.val_mae, 3), "wape": round(final.run.val_wape, 4)},
        "test": final.test,
        "errors_test": {
            name: final.errors[name].to_dict(orient="records")
            for name in ("weekday", "horizon", "closed")
        },
    }


def model_params(
    final: FinalModel, data: SalesData, split: Split, attempts: list[Attempt]
) -> dict[str, object]:
    return {
        "file": f"{final.key}.pt",
        "title": final.title,
        "change": final.change,
        "spec": final.run.spec.as_dict(),
        "epochs": final.run.fit.epochs,
        "member_epochs": list(final.run.epochs),
        "search_trained_on": period(data.days, split.train),
        "early_stopping_on": period(data.days, split.validation),
        "final_trained_on": [iso(data.days[0]), iso(data.days[split.validation.stop - 1])],
        "tested_on": period(data.days, split.test),
        "attempts": [
            {
                "change": attempt.change.title,
                "val_mae": round(attempt.result.val_mae, 3),
                "val_wape": round(attempt.result.val_wape, 4),
                "better_than_previous": attempt.better,
            }
            for attempt in attempts
        ],
    }


def model_entry(final: FinalModel) -> dict[str, object]:
    return {
        "file": f"{final.key}.pt",
        "title": final.title,
        "change": final.change,
        "val_mae": round(final.run.val_mae, 3),
        "val_wape": round(final.run.val_wape, 4),
        **final.test,
        "accuracy_percent": round(100 - 100 * final.test["wape"], 2),
        "weekly_accuracy_percent": round(100 - 100 * final.test["weekly_wape"], 2),
    }


def metrics_payload(
    data: SalesData,
    split: Split,
    better: FinalModel,
    finals: list[FinalModel],
    runs: list[dict[str, int | float | bool]],
) -> dict[str, object]:
    spec = better.run.spec
    baseline_scores = [
        {"name": name, **scores(better.backtest.actual, better.backtest.forecasts[name])}
        for name in ("naive_week", "moving_average")
    ]
    titles = {"naive_week": "Как неделю назад", "moving_average": "Скользящее среднее"}
    return {
        "data": {
            "from": iso(data.days[0]),
            "to": iso(data.days[-1]),
            "items": len(data.codes),
            "rows": int(data.qty.size),
            "synthetic": False,
        },
        "split": {
            "train": period(data.days, split.train),
            "validation": period(data.days, split.validation),
            "test": period(data.days, split.test),
        },
        "horizon_days": 7,
        "chosen": {
            "window": spec.window,
            "layers": spec.layers,
            "hidden": spec.hidden,
            "learning_rate": spec.learning_rate,
            "epochs": better.run.fit.epochs,
        },
        "scores": [
            {"name": "gru", "title": "Нейросеть GRU", **better.test},
            *(
                {"name": row["name"], "title": titles[str(row["name"])], **row}
                for row in baseline_scores
            ),
        ],
        "runs": runs,
        "models": [model_entry(final) for final in finals],
        "better_model": f"{better.key}.pt",
        "accuracy_percent": round(100 - 100 * better.test["wape"], 2),
        "weekly_wape": better.test["weekly_wape"],
        "weekly_accuracy_percent": round(100 - 100 * better.test["weekly_wape"], 2),
    }
