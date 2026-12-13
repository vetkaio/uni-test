from backend.app.errors import AppError
from backend.app.repos import daily_sales
from backend.app.services import dataset

NO_SALES = AppError(
    "no_sales",
    "В базе нет продаж за период набора. Наполните базу командой seed.",
    409,
)


def passport() -> dict[str, object]:
    source, first, last = dataset.source()
    days, items, rows = daily_sales.passport_counts(first, last)
    if rows == 0:
        raise NO_SALES
    return {
        "source": source,
        "from": first.isoformat(),
        "to": last.isoformat(),
        "days": days,
        "items": items,
        "rows": rows,
        "daily": [
            {"day": day.isoformat(), "qty": qty}
            for day, qty in daily_sales.qty_per_day(first, last)
        ],
    }
