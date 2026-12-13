from collections import defaultdict
from datetime import date

from sqlalchemy import delete, distinct, func, insert, select, update
from sqlalchemy.exc import IntegrityError

from backend.app.db import session
from backend.app.models import Category, DailySale, MenuItem


def _increment(day: date, item_id: int, qty: int, revenue_cents: int) -> bool:
    query = (
        update(DailySale)
        .where(DailySale.day == day, DailySale.item_id == item_id)
        .values(qty=DailySale.qty + qty, revenue_cents=DailySale.revenue_cents + revenue_cents)
        .execution_options(synchronize_session=False)
    )
    return session().execute(query).rowcount > 0


def record(day: date, item_id: int, qty: int, revenue_cents: int) -> None:
    if _increment(day, item_id, qty, revenue_cents):
        return
    try:
        with session().begin_nested():
            session().execute(
                insert(DailySale).values(
                    day=day, item_id=item_id, qty=qty, revenue_cents=revenue_cents
                )
            )
    except IntegrityError:
        if not _increment(day, item_id, qty, revenue_cents):
            raise


def existing_keys() -> set[tuple[date, int]]:
    rows = session().execute(select(DailySale.day, DailySale.item_id))
    return {(row.day, row.item_id) for row in rows}


def add_many(rows: list[dict[str, object]]) -> None:
    if rows:
        session().execute(insert(DailySale), rows)


def replace_many(rows: list[tuple[date, int, int, int]]) -> None:
    items_by_day: dict[date, list[int]] = defaultdict(list)
    for day, item_id, _, _ in rows:
        items_by_day[day].append(item_id)
    for day, item_ids in items_by_day.items():
        session().execute(
            delete(DailySale)
            .where(DailySale.day == day, DailySale.item_id.in_(item_ids))
            .execution_options(synchronize_session=False)
        )
    add_many(
        [
            {"day": day, "item_id": item_id, "qty": qty, "revenue_cents": revenue_cents}
            for day, item_id, qty, revenue_cents in rows
        ]
    )


def passport_counts(first: date, last: date) -> tuple[int, int, int]:
    query = select(
        func.count(distinct(DailySale.day)),
        func.count(distinct(DailySale.item_id)),
        func.count(DailySale.id),
    ).where(DailySale.day.between(first, last))
    days, items, rows = session().execute(query).one()
    return int(days), int(items), int(rows)


def qty_per_day(first: date, last: date) -> list[tuple[date, int]]:
    query = (
        select(DailySale.day, func.sum(DailySale.qty))
        .where(DailySale.day.between(first, last))
        .group_by(DailySale.day)
        .order_by(DailySale.day)
    )
    return [(day, int(qty)) for day, qty in session().execute(query)]


def by_day(first: date, last: date) -> dict[date, tuple[int, int]]:
    query = (
        select(DailySale.day, func.sum(DailySale.qty), func.sum(DailySale.revenue_cents))
        .where(DailySale.day.between(first, last))
        .group_by(DailySale.day)
    )
    return {day: (int(qty), int(revenue)) for day, qty, revenue in session().execute(query)}


def by_category(first: date, last: date) -> list[tuple[int, str, int, int]]:
    revenue = func.sum(DailySale.revenue_cents)
    query = (
        select(Category.id, Category.name, revenue, func.sum(DailySale.qty))
        .join(MenuItem, MenuItem.id == DailySale.item_id)
        .join(Category, Category.id == MenuItem.category_id)
        .where(DailySale.day.between(first, last))
        .group_by(Category.id, Category.name)
        .order_by(revenue.desc(), Category.id)
    )
    return [(cid, name, int(rev), int(qty)) for cid, name, rev, qty in session().execute(query)]


def by_item(first: date, last: date) -> list[tuple[int, str, int, int]]:
    revenue = func.sum(DailySale.revenue_cents)
    query = (
        select(MenuItem.id, MenuItem.name, revenue, func.sum(DailySale.qty))
        .join(MenuItem, MenuItem.id == DailySale.item_id)
        .where(DailySale.day.between(first, last))
        .group_by(MenuItem.id, MenuItem.name)
        .order_by(revenue.desc(), MenuItem.id)
    )
    return [(iid, name, int(rev), int(qty)) for iid, name, rev, qty in session().execute(query)]


def top_items(day: date, limit: int) -> list[tuple[int, str, int]]:
    query = (
        select(MenuItem.id, MenuItem.name, DailySale.qty)
        .join(MenuItem, MenuItem.id == DailySale.item_id)
        .where(DailySale.day == day, DailySale.qty > 0)
        .order_by(DailySale.qty.desc(), MenuItem.id)
        .limit(limit)
    )
    return [(item_id, name, qty) for item_id, name, qty in session().execute(query)]


def qty_by_item(first: date, last: date) -> dict[int, int]:
    query = (
        select(DailySale.item_id, func.sum(DailySale.qty))
        .where(DailySale.day.between(first, last))
        .group_by(DailySale.item_id)
    )
    return {item_id: int(qty) for item_id, qty in session().execute(query)}


def item_days(item_id: int, first: date, last: date) -> dict[date, int]:
    query = select(DailySale.day, DailySale.qty).where(
        DailySale.item_id == item_id, DailySale.day.between(first, last)
    )
    return {day: int(qty) for day, qty in session().execute(query)}


def item_qty_between(first: date, last: date) -> dict[tuple[date, int], int]:
    query = select(DailySale.day, DailySale.item_id, DailySale.qty).where(
        DailySale.day.between(first, last)
    )
    return {(day, item_id): qty for day, item_id, qty in session().execute(query)}
