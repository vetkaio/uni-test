from sqlalchemy import select

from backend.app.clock import utc_now
from backend.app.db import session
from backend.app.enums import Role
from backend.app.models import User


def by_id(user_id: int) -> User | None:
    return session().get(User, user_id)


def by_email(email: str) -> User | None:
    return session().scalar(select(User).where(User.email == email))


def everyone() -> list[User]:
    return list(session().scalars(select(User).order_by(User.id)))


def add(email: str, password_hash: str, name: str, role: Role) -> User:
    account = User(
        email=email,
        password_hash=password_hash,
        name=name,
        role=role,
        is_active=True,
        created_at=utc_now(),
    )
    session().add(account)
    session().flush()
    return account


def update(
    account: User,
    name: str | None = None,
    role: Role | None = None,
    is_active: bool | None = None,
    password_hash: str | None = None,
) -> None:
    if name is not None:
        account.name = name
    if role is not None:
        account.role = role
    if is_active is not None:
        account.is_active = is_active
    if password_hash is not None:
        account.password_hash = password_hash
    session().flush()
