import textwrap
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib import dates
from matplotlib.ticker import MaxNLocator

from ml.evaluation.analysis import WEEKDAYS
from ml.reporting.plots_data import DPI, GRID, figure

INK = "#191919"
MUTED = "#666666"
COLORS = {
    "model1": "#9dc8f7",
    "model2": "#257de0",
    "model3": "#6a4ce2",
    "model4": "#008a17",
    "gru": "#257de0",
    "naive_week": "#f47230",
    "moving_average": "#00b894",
}


def in_column(text: str, width: int) -> str:
    return "\n".join(line for part in text.split(": ") for line in textwrap.wrap(part, width))


def learning_curves(histories: list[tuple[str, list[float], list[float], int]], path: Path) -> None:
    sheet = figure(13, 4.5)
    panels = sheet.subplots(1, len(histories), sharey=True)
    for axes, (title, train_loss, val_loss, best) in zip(panels, histories, strict=True):
        axes.plot(np.arange(1, len(train_loss) + 1), train_loss, color=COLORS["gru"], linewidth=2)
        axes.plot(
            np.arange(1, len(val_loss) + 1), val_loss, color=COLORS["naive_week"], linewidth=2
        )
        axes.axvline(best, color=MUTED, linestyle="--", linewidth=1)
        axes.legend(["Обучающая часть", "Проверочная часть", f"Лучшая эпоха: {best}"])
        axes.set_title(in_column(title, 24))
        axes.set_xlabel("Эпоха")
        axes.xaxis.set_major_locator(MaxNLocator(integer=True))
        axes.grid(color=GRID)
    panels[0].set_ylabel("Потеря MSE на масштабированных продажах")
    sheet.savefig(path, dpi=DPI)


def forecast_vs_actual(
    days: pd.DatetimeIndex,
    actual: np.ndarray,
    forecasts: dict[str, np.ndarray],
    names: list[str],
    picks: list[int],
    path: Path,
) -> None:
    sheet = figure(13, 9)
    grid = sheet.subplots(3, 2, sharex=True)
    moments = days.to_numpy()
    for axes, item in zip(grid.flat, picks, strict=True):
        axes.plot(moments, actual[:, item], color=INK, linewidth=2)
        axes.plot(moments, forecasts["gru"][:, item], color=COLORS["gru"], linewidth=2)
        axes.plot(
            moments, forecasts["naive_week"][:, item], color=COLORS["naive_week"], linewidth=2
        )
        axes.set_title(names[item])
        axes.set_ylabel("Штук в день")
        axes.grid(color=GRID)
        axes.xaxis.set_major_formatter(dates.DateFormatter("%d.%m"))
    grid.flat[0].legend(["Факт", "Нейросеть GRU", "Как неделю назад"])
    sheet.suptitle("Тестовый период: факт и прогнозы блоками по 7 дней")
    sheet.savefig(path, dpi=DPI)


def model_comparison(rows: list[tuple[str, str, float, float]], path: Path) -> None:
    sheet = figure(13, 4.8)
    left, right = sheet.subplots(1, 2)
    titles = [in_column(title, 12) for _, title, _, _ in rows]
    colors = [COLORS[key] for key, _, _, _ in rows]
    mae_bars = left.bar(titles, [value for _, _, value, _ in rows], color=colors)
    left.bar_label(mae_bars, fmt="%.2f", color=INK)
    left.set_title("MAE на тестовом периоде")
    left.set_ylabel("Штук в день на товар")
    wape_bars = right.bar(titles, [100 * value for _, _, _, value in rows], color=colors)
    right.bar_label(wape_bars, fmt="%.1f %%", color=INK)
    right.set_title("WAPE на тестовом периоде")
    right.set_ylabel("Процент от фактических продаж")
    for axes in (left, right):
        axes.grid(axis="y", color=GRID)
        axes.set_axisbelow(True)
        axes.tick_params(axis="x", labelsize=9)
    sheet.suptitle("Сравнение моделей: меньше — лучше")
    sheet.savefig(path, dpi=DPI)


def before_after(errors: list[dict[str, pd.DataFrame]], path: Path) -> None:
    sheet = figure(13, 4.5)
    left, right = sheet.subplots(1, 2)
    width = 0.8 / len(errors)
    labels = [f"Модель {index}" for index in range(1, len(errors) + 1)]
    for index, table in enumerate(errors):
        shift = (index - (len(errors) - 1) / 2) * width
        color = COLORS[f"model{index + 1}"]
        left.bar(np.arange(7) + shift, table["weekday"]["mae"], width, color=color)
        horizon = table["horizon"]["horizon_day"].to_numpy()
        right.bar(horizon + shift, table["horizon"]["mae"], width, color=color)
    left.set_xticks(np.arange(7), WEEKDAYS)
    left.set_title("MAE по дням недели")
    right.set_xticks(np.arange(1, 8))
    right.set_xlabel("День горизонта прогноза")
    right.set_title("MAE по дню горизонта")
    for axes in (left, right):
        axes.set_ylabel("Штук в день на товар")
        axes.grid(axis="y", color=GRID)
        axes.set_axisbelow(True)
        axes.legend(labels)
    sheet.suptitle("Тестовый период: ошибка моделей до и после изменений")
    sheet.savefig(path, dpi=DPI)
