from dataclasses import dataclass
from datetime import date

from backend.app.clock import today
from backend.app.errors import AppError
from backend.app.services import dataset, forecast, reports


@dataclass(frozen=True)
class Money:
    cents: int


type Cell = str | int | float | Money


@dataclass(frozen=True)
class Table:
    heading: str
    columns: list[str]
    rows: list[list[Cell]]


@dataclass(frozen=True)
class Report:
    title: str
    subtitle: str
    tables: list[Table]


def _ru(day: date) -> str:
    return day.strftime("%d.%m.%Y")


def sales(first: date, last: date) -> Report:
    summary = reports.summary(first, last)
    currency = dataset.source()[0]["currency"]
    money = f"Выручка, {currency}"
    days = summary["days"]
    return Report(
        title=f"Отчёт о продажах за {_ru(first)} — {_ru(last)}",
        subtitle=f"Создан {_ru(today())}. Суммы в валюте набора данных: {currency}.",
        tables=[
            Table(
                "Итоги",
                ["Показатель", "Значение"],
                [
                    [money, Money(summary["revenue_cents"])],
                    ["Продано, шт.", summary["qty"]],
                    ["Дней в периоде", len(days)],
                ],
            ),
            Table(
                "По дням",
                ["Дата", "Продано, шт.", money],
                [[row["day"], row["qty"], Money(row["revenue_cents"])] for row in days],
            ),
            Table(
                "По категориям",
                ["Категория", "Продано, шт.", money],
                [
                    [row["name"], row["qty"], Money(row["revenue_cents"])]
                    for row in summary["categories"]
                ],
            ),
            Table(
                "По блюдам",
                ["Блюдо", "Продано, шт.", money],
                [
                    [row["name"], row["qty"], Money(row["revenue_cents"])]
                    for row in summary["items"]
                ],
            ),
        ],
    )


def _metric_rows(entries: object, keys: list[str]) -> list[list[Cell]]:
    if not isinstance(entries, list):
        raise AppError(
            "model_broken",
            "В metrics.json нет нужных разделов. Администратору нужно запустить обучение заново.",
            503,
        )
    return [[entry[key] for key in keys] for entry in entries]


def forecast_report() -> Report:
    overview = forecast.overview()
    metrics = forecast.metrics()
    items = overview["items"]
    first = date.fromisoformat(overview["from"])
    last = date.fromisoformat(overview["to"])
    return Report(
        title=f"Прогноз спроса на {_ru(first)} — {_ru(last)}",
        subtitle=(
            f"Создан {_ru(today())}. Точность лучшей модели: {metrics['accuracy_percent']} %."
        ),
        tables=[
            Table(
                "Прогноз на 7 дней по блюдам",
                ["Блюдо", "Категория", "Продано за прошлую неделю, шт.", "Прогноз, шт."],
                [
                    [row["name"], row["category"], row["last_week_qty"], row["forecast_qty"]]
                    for row in items
                ]
                + [
                    [
                        "Итого",
                        "",
                        sum(row["last_week_qty"] for row in items),
                        round(sum(row["forecast_qty"] for row in items), 2),
                    ]
                ],
            ),
            Table(
                "Точность моделей",
                ["Модель", "MAE", "RMSE", "WAPE"],
                _metric_rows(metrics["scores"], ["title", "mae", "rmse", "wape"]),
            ),
            Table(
                "До и после улучшения сети",
                ["Модель", "Изменение", "MAE", "RMSE", "WAPE"],
                _metric_rows(metrics["models"], ["title", "change", "mae", "rmse", "wape"]),
            ),
        ],
    )
