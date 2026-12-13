from collections import defaultdict
from datetime import date, timedelta

from backend.app.enums import Role
from backend.app.repos import categories, daily_sales, feedback, menu_items, orders, users
from backend.app.services import accounts, dataset, seed_orders

DEMO_USERS = (
    ("admin@pos.local", "Admin-2026", "Администратор", Role.ADMIN),
    ("manager@pos.local", "Manager-2026", "Менеджер", Role.MANAGER),
    ("waiter@pos.local", "Waiter-2026", "Официант", Role.WAITER),
)
ORDER_DAYS = 7


def _menu() -> int:
    rows = dataset.menu_rows()
    known = menu_items.by_codes()
    added = 0
    for code, name, category_name, price_cents in rows:
        group = categories.by_name(category_name) or categories.add(category_name)
        if code not in known:
            menu_items.add(code, group.id, name, price_cents)
            added += 1
    return added


def _sales(rows: list[tuple[date, str, int]]) -> int:
    dishes = menu_items.by_codes()
    existing = daily_sales.existing_keys()
    fresh = []
    for day, code, qty in rows:
        dish = dishes[code]
        if (day, dish.id) not in existing:
            fresh.append(
                {
                    "day": day,
                    "item_id": dish.id,
                    "qty": qty,
                    "revenue_cents": qty * dish.price_cents,
                }
            )
    daily_sales.add_many(fresh)
    return len(fresh)


def _users() -> list[int]:
    ids = []
    for email, password, name, role in DEMO_USERS:
        account = users.by_email(email) or accounts.create(email, password, name, role)
        ids.append(account.id)
    return ids


def _orders(waiters: list[int], last: date) -> int:
    if orders.has_any():
        return 0
    first = last - timedelta(days=ORDER_DAYS - 1)
    sold: dict[date, dict[int, int]] = defaultdict(dict)
    for (day, item_id), qty in daily_sales.item_qty_between(first, last).items():
        if qty > 0:
            sold[day][item_id] = qty
    dishes = {dish.id: dish for dish in menu_items.by_codes().values()}
    return seed_orders.build(sold, dishes, waiters)


def _feedback(waiter_id: int) -> int:
    if feedback.has_any():
        return 0
    waiter = users.by_id(waiter_id)
    if waiter is None:
        return 0
    feedback.add(
        waiter.id,
        waiter.name,
        waiter.email,
        "Печать чека",
        "Прошу добавить в карточку заказа кнопку повторной печати чека.",
    )
    feedback.add(
        None,
        "Анна Смирнова",
        "anna@example.ru",
        "Меню на сайте",
        "Подскажите, пожалуйста, будет ли в меню хлеб без глютена?",
    )
    return 2


def run() -> dict[str, int]:
    menu_added = _menu()
    rows = dataset.sales_rows()
    if not rows:
        raise dataset.empty_sales()
    sales_added = _sales(rows)
    staff = _users()
    return {
        "блюд добавлено": menu_added,
        "строк продаж добавлено": sales_added,
        "заказов создано": _orders(staff, max(day for day, _, _ in rows)),
        "обращений создано": _feedback(staff[2]),
    }
