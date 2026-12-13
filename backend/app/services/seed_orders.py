import random
from collections import Counter
from datetime import date, timedelta

from backend.app.clock import cafe_moment
from backend.app.enums import Channel, OrderStatus, PaymentMethod
from backend.app.models import MenuItem
from backend.app.repos import order_lines, orders

type Lines = list[tuple[int, int]]


def _order_row(
    rng: random.Random, day: date, minute: int, waiters: list[int], status: OrderStatus
) -> dict[str, object]:
    opened = cafe_moment(day, 10 + minute // 60, minute % 60)
    hall = rng.random() >= 0.2
    closed = status == OrderStatus.CLOSED
    return {
        "table_no": rng.randint(1, 12) if hall else None,
        "channel": Channel.HALL if hall else Channel.TAKEAWAY,
        "status": status,
        "waiter_id": rng.choice(waiters),
        "opened_at": opened,
        "closed_at": (
            min(opened + timedelta(minutes=rng.randint(15, 70)), cafe_moment(day, 23, 59))
            if closed
            else None
        ),
        "payment_method": rng.choice(list(PaymentMethod)) if closed else None,
    }


def _store(rows: list[dict[str, object]], lines: list[Lines], dishes: dict[int, MenuItem]) -> None:
    ids = orders.add_many(rows)
    order_lines.add_many(
        [
            {
                "order_id": order_id,
                "item_id": item_id,
                "name": dishes[item_id].name,
                "unit_price_cents": dishes[item_id].price_cents,
                "qty": qty,
            }
            for order_id, order in zip(ids, lines, strict=True)
            for item_id, qty in order
        ]
    )


def build(sold: dict[date, dict[int, int]], dishes: dict[int, MenuItem], waiters: list[int]) -> int:
    rng = random.Random(2026)
    rows: list[dict[str, object]] = []
    lines: list[Lines] = []
    for day in sorted(sold):
        units = [item_id for item_id, qty in sorted(sold[day].items()) for _ in range(qty)]
        rng.shuffle(units)
        baskets: list[Lines] = []
        while units:
            size = rng.randint(1, 6)
            baskets.append(sorted(Counter(units[:size]).items()))
            units = units[size:]
        minutes = sorted(rng.randint(0, 13 * 60 - 1) for _ in baskets)
        for minute, basket in zip(minutes, baskets, strict=True):
            rows.append(_order_row(rng, day, minute, waiters, OrderStatus.CLOSED))
            lines.append(basket)
    last_day = max(sold)
    active = sorted(dish_id for dish_id, dish in dishes.items() if dish.is_active)
    for minute in (600, 640, 690):
        rows.append(_order_row(rng, last_day, minute, waiters, OrderStatus.OPEN))
        picked = rng.sample(active, k=min(3, len(active)))
        lines.append([(item_id, rng.randint(1, 2)) for item_id in sorted(picked)])
    _store(rows, lines, dishes)
    return len(rows)
