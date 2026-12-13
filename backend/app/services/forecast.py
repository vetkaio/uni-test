from datetime import date, timedelta

from backend.app.clock import days_between
from backend.app.errors import AppError
from backend.app.repos import daily_sales, menu_items
from backend.app.services import artifacts, menu
from backend.app.services.artifacts import MODEL_MISSING, Number

HISTORY_DAYS = 56
LAST_WEEK_DAYS = 7


def _tidy(value: Number) -> Number:
    rounded = round(value, 2)
    return int(rounded) if float(rounded).is_integer() else rounded


def _model_forecast() -> list[tuple[date, str, Number]]:
    artifacts.metrics()
    rows = artifacts.forecast_rows()
    if not rows:
        raise MODEL_MISSING
    return rows


def forecast_next(limit: int) -> dict[str, object] | None:
    rows = artifacts.forecast_rows()
    if not rows:
        return None
    first = min(when for when, _, _ in rows)
    dishes = menu_items.by_codes()
    picked = [(dishes[code], qty) for when, code, qty in rows if when == first and code in dishes]
    picked.sort(key=lambda pair: (-pair[1], pair[0].id))
    return {
        "day": first.isoformat(),
        "items": [
            {"item_id": dish.id, "name": dish.name, "qty": _tidy(qty)}
            for dish, qty in picked[:limit]
        ],
    }


def overview() -> dict[str, object]:
    rows = _model_forecast()
    data_end = min(when for when, _, _ in rows) - timedelta(days=1)
    totals: dict[str, Number] = {}
    for _, code, qty in rows:
        totals[code] = totals.get(code, 0) + qty
    sold = daily_sales.qty_by_item(data_end - timedelta(days=LAST_WEEK_DAYS - 1), data_end)
    items = [
        {
            "item_id": dish.id,
            "name": dish.name,
            "category": dish.category.name,
            "last_week_qty": sold.get(dish.id, 0),
            "forecast_qty": _tidy(totals[code]),
        }
        for code, dish in menu_items.by_codes().items()
        if code in totals
    ]
    items.sort(key=lambda entry: (-float(entry["forecast_qty"]), int(entry["item_id"])))
    return {
        "from": min(when for when, _, _ in rows).isoformat(),
        "to": max(when for when, _, _ in rows).isoformat(),
        "items": items,
    }


def item_forecast(item_id: int) -> dict[str, object]:
    rows = _model_forecast()
    dish = menu.item(item_id)
    ahead = sorted((when, qty) for when, code, qty in rows if code == dish.code)
    if not ahead:
        raise AppError(
            "forecast_missing",
            f"Для блюда «{dish.name}» прогноза нет: оно появилось после обучения модели. "
            "Администратору нужно запустить обучение заново.",
            404,
        )
    data_end = ahead[0][0] - timedelta(days=1)
    data_start = data_end - timedelta(days=HISTORY_DAYS - 1)
    sold = daily_sales.item_days(dish.id, data_start, data_end)
    return {
        "item": {"id": dish.id, "name": dish.name, "category": dish.category.name},
        "history": [
            {"day": day.isoformat(), "qty": sold.get(day, 0)}
            for day in days_between(data_start, data_end)
        ],
        "forecast": [{"day": when.isoformat(), "qty": _tidy(qty)} for when, qty in ahead],
        "backtest": artifacts.backtest_rows(dish.code),
    }


def metrics() -> dict[str, object]:
    data = artifacts.metrics()
    data["plots"] = [f"/api/plots/{name}" for name in artifacts.plot_names()]
    return data
