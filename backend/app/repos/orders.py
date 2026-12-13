from datetime import datetime

from sqlalchemy import func, insert, select
from sqlalchemy.orm import selectinload

from backend.app.db import session
from backend.app.enums import Channel, OrderStatus, PaymentMethod
from backend.app.models import Order, OrderLine

WITH_DETAILS = (selectinload(Order.lines), selectinload(Order.waiter))


def by_id(order_id: int, lock: bool = False) -> Order | None:
    query = select(Order).where(Order.id == order_id).options(*WITH_DETAILS)
    if lock:
        query = query.with_for_update()
    return session().scalar(query.execution_options(populate_existing=True))


def opened_between(start: datetime, end: datetime, status: OrderStatus | None) -> list[Order]:
    query = (
        select(Order)
        .where(Order.opened_at >= start, Order.opened_at < end)
        .options(*WITH_DETAILS)
        .order_by(Order.opened_at.desc(), Order.id.desc())
    )
    if status is not None:
        query = query.where(Order.status == status)
    return list(session().scalars(query))


def latest_of(waiter_id: int, limit: int) -> list[Order]:
    query = (
        select(Order)
        .where(Order.waiter_id == waiter_id)
        .options(*WITH_DETAILS)
        .order_by(Order.opened_at.desc(), Order.id.desc())
        .limit(limit)
    )
    return list(session().scalars(query))


def totals_by_waiter(start: datetime, end: datetime) -> list[tuple[int, OrderStatus, int, int]]:
    query = (
        select(
            Order.waiter_id,
            Order.status,
            func.count(func.distinct(Order.id)),
            func.coalesce(func.sum(OrderLine.qty * OrderLine.unit_price_cents), 0),
        )
        .outerjoin(OrderLine, OrderLine.order_id == Order.id)
        .where(Order.opened_at >= start, Order.opened_at < end)
        .group_by(Order.waiter_id, Order.status)
    )
    return [
        (waiter, status, count, total) for waiter, status, count, total in session().execute(query)
    ]


def count_opened(start: datetime, end: datetime, status: OrderStatus) -> int:
    query = select(func.count(Order.id)).where(
        Order.opened_at >= start, Order.opened_at < end, Order.status == status
    )
    return session().scalar(query) or 0


def count_closed(start: datetime, end: datetime) -> int:
    query = select(func.count(Order.id)).where(
        Order.status == OrderStatus.CLOSED, Order.closed_at >= start, Order.closed_at < end
    )
    return session().scalar(query) or 0


def closed_revenue(start: datetime, end: datetime) -> int:
    query = (
        select(func.sum(OrderLine.qty * OrderLine.unit_price_cents))
        .join(Order, Order.id == OrderLine.order_id)
        .where(Order.status == OrderStatus.CLOSED, Order.closed_at >= start, Order.closed_at < end)
    )
    return session().scalar(query) or 0


def has_any() -> bool:
    return session().scalar(select(Order.id).limit(1)) is not None


def add(table_no: int | None, channel: Channel, waiter_id: int, opened_at: datetime) -> Order:
    entry = Order(
        table_no=table_no,
        channel=channel,
        status=OrderStatus.OPEN,
        waiter_id=waiter_id,
        opened_at=opened_at,
    )
    session().add(entry)
    session().flush()
    return entry


def add_many(rows: list[dict[str, object]]) -> list[int]:
    if not rows:
        return []
    query = insert(Order).returning(Order.id, sort_by_parameter_order=True)
    return list(session().scalars(query, rows))


def close(entry: Order, closed_at: datetime, payment_method: PaymentMethod) -> None:
    entry.status = OrderStatus.CLOSED
    entry.closed_at = closed_at
    entry.payment_method = payment_method
    session().flush()


def cancel(entry: Order) -> None:
    entry.status = OrderStatus.CANCELLED
    session().flush()
