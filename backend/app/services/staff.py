from backend.app.enums import Role
from backend.app.errors import AppError, not_found
from backend.app.models import User
from backend.app.repos import users
from backend.app.services import accounts


def everyone() -> list[User]:
    return users.everyone()


def create(email: str, password: str, name: str, role: Role) -> User:
    return accounts.create(email, password, name, role)


def update(
    actor: User, user_id: int, name: str | None, role: Role | None, is_active: bool | None
) -> User:
    account = users.by_id(user_id)
    if account is None:
        raise not_found("Пользователь не найден. Обновите список пользователей.")
    if account.id == actor.id and (is_active is False or (role is not None and role != Role.ADMIN)):
        raise AppError(
            "self_change",
            "Нельзя отключить себя или снять с себя роль администратора. "
            "Попросите об этом другого администратора.",
            409,
        )
    users.update(account, name=name, role=role, is_active=is_active)
    return account
