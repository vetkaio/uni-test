from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.app.db import session
from backend.app.models import MenuItem


def by_id(item_id: int) -> MenuItem | None:
    return session().get(MenuItem, item_id)


def by_code(code: str) -> MenuItem | None:
    return session().scalar(select(MenuItem).where(MenuItem.code == code))


def all_items(include_inactive: bool) -> list[MenuItem]:
    query = select(MenuItem).order_by(MenuItem.name, MenuItem.id)
    if not include_inactive:
        query = query.where(MenuItem.is_active.is_(True))
    return list(session().scalars(query))


def in_category(category_id: int) -> list[MenuItem]:
    query = select(MenuItem).where(MenuItem.category_id == category_id).order_by(MenuItem.name)
    return list(session().scalars(query))


def by_codes() -> dict[str, MenuItem]:
    query = select(MenuItem).options(selectinload(MenuItem.category))
    return {dish.code: dish for dish in session().scalars(query)}


def by_ids(item_ids: list[int]) -> dict[int, MenuItem]:
    query = select(MenuItem).where(MenuItem.id.in_(item_ids))
    return {dish.id: dish for dish in session().scalars(query)}


def add(code: str, category_id: int, name: str, price_cents: int) -> MenuItem:
    dish = MenuItem(
        code=code, category_id=category_id, name=name, price_cents=price_cents, is_active=True
    )
    session().add(dish)
    session().flush()
    return dish


def update(
    dish: MenuItem,
    name: str | None,
    price_cents: int | None,
    category_id: int | None,
    is_active: bool | None,
) -> None:
    if name is not None:
        dish.name = name
    if price_cents is not None:
        dish.price_cents = price_cents
    if category_id is not None:
        dish.category_id = category_id
    if is_active is not None:
        dish.is_active = is_active
    session().flush()
    session().expire(dish, ["category"])
