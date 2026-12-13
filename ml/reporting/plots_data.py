from pathlib import Path

import pandas as pd
from matplotlib import dates
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from ml.evaluation.analysis import WEEKDAYS
from ml.features.loading import SalesData

DAILY = "#84b9f3"
SMOOTH = "#1757ac"
ACCENT = "#f47230"
GRID = "#e5e5e5"
CATEGORY_COLORS = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17")
MONTHS = ("янв", "фев", "мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя", "дек")
DPI = 120


def figure(width: float, height: float) -> Figure:
    canvas = Figure(figsize=(width, height), layout="constrained")
    FigureCanvasAgg(canvas)
    return canvas


def sales_overview(data: SalesData, path: Path) -> None:
    sheet = figure(13, 8)
    top, bottom = sheet.subplots(2, 1)
    totals = data.qty.sum(axis=1)
    moments = data.days.to_numpy()
    top.plot(moments, totals, color=DAILY, linewidth=1)
    top.plot(moments, pd.Series(totals).rolling(7).mean().to_numpy(), color=SMOOTH, linewidth=2)
    top.legend(["Продажи за день", "Среднее за 7 дней"])
    top.set_title("Продажи 28 товаров пекарни по дням")
    top.set_ylabel("Штук в день")
    top.xaxis.set_major_formatter(dates.DateFormatter("%m.%Y"))
    recent = slice(len(data.days) - 56, len(data.days))
    weekend = data.days[recent].day_of_week.to_numpy() >= 5
    bottom.plot(moments[recent], totals[recent], color=DAILY, linewidth=2)
    bottom.scatter(
        moments[recent][~weekend], totals[recent][~weekend], color=SMOOTH, s=30, zorder=3
    )
    bottom.scatter(moments[recent][weekend], totals[recent][weekend], color=ACCENT, s=30, zorder=3)
    bottom.legend(["Продажи за день", "Понедельник — пятница", "Суббота и воскресенье"])
    bottom.set_title("Последние 8 недель: недельный ритм")
    bottom.set_ylabel("Штук в день")
    bottom.xaxis.set_major_formatter(dates.DateFormatter("%d.%m"))
    for axes in (top, bottom):
        axes.grid(color=GRID)
    sheet.savefig(path, dpi=DPI)


def data_overview(data: SalesData, path: Path) -> None:
    sheet = figure(13, 5)
    left, right = sheet.subplots(1, 2)
    open_days = ~data.closed
    categories = list(dict.fromkeys(data.categories))
    weekday = data.days.day_of_week.to_numpy()
    month = data.days.month.to_numpy()
    for color, category in zip(CATEGORY_COLORS, categories, strict=False):
        columns = [index for index, name in enumerate(data.categories) if name == category]
        daily = data.qty[:, columns].sum(axis=1)
        level = daily[open_days].mean()
        by_weekday = [daily[open_days & (weekday == day)].mean() / level for day in range(7)]
        by_month = [daily[open_days & (month == number)].mean() / level for number in range(1, 13)]
        left.plot(WEEKDAYS, by_weekday, color=color, linewidth=2, marker="o", label=category)
        right.plot(MONTHS, by_month, color=color, linewidth=2, marker="o", label=category)
    left.set_title("Недельный ритм (дни работы)")
    right.set_title("Сезонность по месяцам (дни работы)")
    for axes in (left, right):
        axes.axhline(1.0, color="#9c9c9c", linewidth=1)
        axes.set_ylabel("Доля от среднего дня категории")
        axes.grid(color=GRID)
    right.legend(ncol=2)
    sheet.savefig(path, dpi=DPI)
