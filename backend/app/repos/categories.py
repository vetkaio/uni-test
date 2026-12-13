from sqlalchemy import func, select

from backend.app.db import session
from backend.app.models import Category


def by_id(category_id: int) -> Category | None:
    return session().get(Category, category_id)


def by_name(name: str) -> Category | None:
    return session().scalar(select(Category).where(Category.name == name))


def ordered() -> list[Category]:
    return list(session().scalars(select(Category).order_by(Category.position, Category.id)))


def add(name: str) -> Category:
    last = session().scalar(select(func.max(Category.position)))
    group = Category(name=name, position=(last if last is not None else 0) + 1)
    session().add(group)
    session().flush()
    return group


def rename(group: Category, name: str) -> None:
    group.name = name
    session().flush()
