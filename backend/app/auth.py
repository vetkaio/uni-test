from collections.abc import Callable
from functools import wraps

from flask import g, session

from backend.app.enums import Role
from backend.app.errors import AppError
from backend.app.models import User
from backend.app.services import accounts

SIGN_IN_NEEDED = AppError("auth_required", "Войдите в систему, чтобы продолжить.", 401)


def _require_user() -> User:
    user_id = session.get("user_id")
    if not isinstance(user_id, int):
        raise SIGN_IN_NEEDED
    user = accounts.session_user(user_id)
    if user is None:
        session.clear()
        raise SIGN_IN_NEEDED
    if not user.is_active:
        session.clear()
        raise AppError(
            "account_disabled",
            "Ваша учётная запись отключена. Обратитесь к администратору.",
            401,
        )
    g.user = user
    return user


def user() -> User:
    return g.user


def optional_user() -> User | None:
    user_id = session.get("user_id")
    if not isinstance(user_id, int):
        return None
    account = accounts.session_user(user_id)
    if account is None or not account.is_active:
        session.clear()
        return None
    return account


def login_required[**P, R](view: Callable[P, R]) -> Callable[P, R]:
    @wraps(view)
    def guarded(*args: P.args, **kwargs: P.kwargs) -> R:
        _require_user()
        return view(*args, **kwargs)

    return guarded


def roles_required[**P, R](*roles: Role) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorate(view: Callable[P, R]) -> Callable[P, R]:
        @wraps(view)
        def guarded(*args: P.args, **kwargs: P.kwargs) -> R:
            if _require_user().role not in roles:
                raise AppError(
                    "forbidden",
                    "У вас нет права на это действие. Обратитесь к администратору.",
                    403,
                )
            return view(*args, **kwargs)

        return guarded

    return decorate


def sign_in(account: User) -> None:
    session.clear()
    session["user_id"] = account.id
    session.permanent = True


def sign_out() -> None:
    session.clear()
