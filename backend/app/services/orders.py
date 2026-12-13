from collections import defaultdict
from datetime import date

from backend.app.clock import day_bounds, day_of, today, utc_now
from backend.app.enums import Channel, OrderStatus, PaymentMethod
from backend.app.errors import AppError, not_found
from backend.app.models import MenuItem, Order, User
from backend.app.repos import daily_sales, menu_items, order_lines, orders

NOT_OPEN = AppError(
    "order_not_open",
    "Заказ уже закрыт или отменён, его нельзя изменить. Обновите список заказов.",
    409,
)


MINE_LIMIT = 50


def mine(waiter: User) -> list[Order]:
    return orders.latest_of(waiter.id, MINE_LIMIT)


def for_day(day: date | None, status: OrderStatus | None) -> list[Order]:
    start, end = day_bounds(day if day is not None else today())
    return orders.opened_between(start, end, status)


def _order(order_id: int, lock: bool = False) -> Order:
    entry = orders.by_id(order_id, lock=lock)
    if entry is None:
        raise not_found("Заказ не найден. Обновите список заказов.")
    return entry


def _open_order(order_id: int) -> Order:
    entry = _order(order_id, lock=True)
    if entry.status != OrderStatus.OPEN:
        raise NOT_OPEN
    return entry


def _orderable(item_ids: list[int]) -> dict[int, MenuItem]:
    dishes = menu_items.by_ids(item_ids)
    for item_id in item_ids:
        dish = dishes.get(item_id)
        if dish is None:
            raise not_found("Блюдо не найдено в меню. Обновите меню и выберите блюдо снова.")
        if not dish.is_active:
            raise AppError(
                "item_inactive",
                f"Блюдо «{dish.name}» сейчас не продаётся. Выберите другое блюдо.",
                409,
            )
    return dishes


def get(order_id: int) -> Order:
    return _order(order_id)


def create(
    waiter: User, table_no: int | None, channel: Channel, lines: list[tuple[int, int]]
) -> Order:
    if channel == Channel.HALL and table_no is None:
        raise AppError("table_required", "Укажите номер стола для заказа в зале.", 400)
    if channel == Channel.TAKEAWAY and table_no is not None:
        raise AppError("table_not_allowed", "У заказа с собой нет стола: уберите номер стола.", 400)
    dishes = _orderable([item_id for item_id, _ in lines])
    entry = orders.add(table_no, channel, waiter.id, utc_now())
    for item_id, qty in lines:
        order_lines.add(entry, dishes[item_id], qty)
    return _order(entry.id)


def add_line(order_id: int, item_id: int, qty: int) -> Order:
    entry = _open_order(order_id)
    dish = _orderable([item_id])[item_id]
    order_lines.add(entry, dish, qty)
    return entry


def remove_line(order_id: int, line_id: int) -> Order:
    entry = _open_order(order_id)
    line = order_lines.by_id(line_id)
    if line is None or line.order_id != entry.id:
        raise not_found("Строка заказа не найдена. Обновите заказ.")
    order_lines.remove(entry, line)
    return entry


def close(order_id: int, payment_method: PaymentMethod) -> Order:
    entry = _open_order(order_id)
    if not entry.lines:
        raise AppError(
            "order_empty",
            "В заказе нет блюд. Добавьте блюда или отмените заказ.",
            409,
        )
    closed_at = utc_now()
    totals: dict[int, list[int]] = defaultdict(lambda: [0, 0])
    for line in entry.lines:
        totals[line.item_id][0] += line.qty
        totals[line.item_id][1] += line.qty * line.unit_price_cents
    orders.close(entry, closed_at, payment_method)
    day = day_of(closed_at)
    for item_id, (qty, revenue_cents) in sorted(totals.items()):
        daily_sales.record(day, item_id, qty, revenue_cents)
    return entry


def cancel(order_id: int) -> Order:
    entry = _open_order(order_id)
    orders.cancel(entry)
    return entry
