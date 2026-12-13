from sqlalchemy import insert

from backend.app.db import session
from backend.app.models import MenuItem, Order, OrderLine


def by_id(line_id: int) -> OrderLine | None:
    return session().get(OrderLine, line_id)


def add(entry: Order, dish: MenuItem, qty: int) -> None:
    line = OrderLine(
        order_id=entry.id,
        item_id=dish.id,
        name=dish.name,
        unit_price_cents=dish.price_cents,
        qty=qty,
    )
    session().add(line)
    session().flush()
    session().expire(entry, ["lines"])


def remove(entry: Order, line: OrderLine) -> None:
    session().delete(line)
    session().flush()
    session().expire(entry, ["lines"])


def add_many(rows: list[dict[str, object]]) -> None:
    if rows:
        session().execute(insert(OrderLine), rows)
