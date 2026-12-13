from datetime import date

from backend.app.clock import day_bounds, days_between, today
from backend.app.enums import OrderStatus
from backend.app.errors import AppError
from backend.app.repos import daily_sales, orders, users
from backend.app.services import forecast

MAX_REPORT_DAYS = 800
TOP_ITEMS = 5


def _period(first: date | None, last: date | None) -> tuple[date, date]:
    if first is None or last is None:
        raise AppError("period_required", "Укажите начало и конец периода отчёта.", 400)
    if first > last:
        raise AppError(
            "period_reversed", "Начало периода позже его конца. Поменяйте даты местами.", 400
        )
    if (last - first).days + 1 > MAX_REPORT_DAYS:
        raise AppError(
            "period_too_long",
            f"Период длиннее {MAX_REPORT_DAYS} дней. Выберите более короткий период.",
            400,
        )
    return first, last


def summary(start: date | None, end: date | None) -> dict[str, object]:
    first, last = _period(start, end)
    per_day = daily_sales.by_day(first, last)
    days = []
    weekdays = dict.fromkeys(range(1, 8), 0)
    for day in days_between(first, last):
        qty, revenue_cents = per_day.get(day, (0, 0))
        days.append({"day": day.isoformat(), "revenue_cents": revenue_cents, "qty": qty})
        weekdays[day.isoweekday()] += revenue_cents
    return {
        "from": first.isoformat(),
        "to": last.isoformat(),
        "revenue_cents": sum(revenue for _, revenue in per_day.values()),
        "qty": sum(qty for qty, _ in per_day.values()),
        "days": days,
        "weekdays": [
            {"weekday": weekday, "revenue_cents": revenue} for weekday, revenue in weekdays.items()
        ],
        "categories": [
            {"category_id": cid, "name": name, "revenue_cents": revenue, "qty": qty}
            for cid, name, revenue, qty in daily_sales.by_category(first, last)
        ],
        "items": [
            {"item_id": iid, "name": name, "revenue_cents": revenue, "qty": qty}
            for iid, name, revenue, qty in daily_sales.by_item(first, last)
        ],
    }


def team(start: date | None, end: date | None) -> dict[str, object]:
    first, last = _period(start, end)
    totals = orders.totals_by_waiter(day_bounds(first)[0], day_bounds(last)[1])
    counts = {(waiter, status): count for waiter, status, count, _ in totals}
    revenue = {waiter: total for waiter, status, _, total in totals if status == OrderStatus.CLOSED}
    rows = [
        {
            "user_id": account.id,
            "name": account.name,
            "role": account.role.value,
            "open_orders": counts.get((account.id, OrderStatus.OPEN), 0),
            "closed_orders": counts.get((account.id, OrderStatus.CLOSED), 0),
            "cancelled_orders": counts.get((account.id, OrderStatus.CANCELLED), 0),
            "revenue_cents": revenue.get(account.id, 0),
        }
        for account in users.everyone()
    ]
    return {
        "from": first.isoformat(),
        "to": last.isoformat(),
        "rows": rows,
        "closed_orders": sum(row["closed_orders"] for row in rows),
        "revenue_cents": sum(row["revenue_cents"] for row in rows),
    }


def dashboard() -> dict[str, object]:
    day = today()
    start, end = day_bounds(day)
    return {
        "today": day.isoformat(),
        "open_orders": orders.count_opened(start, end, OrderStatus.OPEN),
        "closed_orders": orders.count_closed(start, end),
        "revenue_cents": orders.closed_revenue(start, end),
        "top_items": [
            {"item_id": item_id, "name": name, "qty": qty}
            for item_id, name, qty in daily_sales.top_items(day, TOP_ITEMS)
        ],
        "forecast_next": forecast.forecast_next(TOP_ITEMS),
    }
