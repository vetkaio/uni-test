from werkzeug.security import check_password_hash, generate_password_hash

from backend.app.enums import Role
from backend.app.errors import AppError
from backend.app.models import User
from backend.app.repos import users

MIN_PASSWORD = 8
MAX_PASSWORD = 128
BAD_CREDENTIALS = AppError(
    "bad_credentials", "Неверная почта или пароль. Проверьте их и попробуйте снова.", 401
)


def normalized_email(email: str) -> str:
    cleaned = email.strip().lower()
    local, _, domain = cleaned.partition("@")
    if not local or "." not in domain or " " in cleaned or len(cleaned) > 254:
        raise AppError("invalid_email", "Укажите адрес почты вида name@example.ru.", 400)
    return cleaned


def password_hash(password: str) -> str:
    if not MIN_PASSWORD <= len(password) <= MAX_PASSWORD:
        raise AppError(
            "weak_password",
            f"Пароль должен быть от {MIN_PASSWORD} до {MAX_PASSWORD} символов. "
            "Придумайте другой пароль.",
            400,
        )
    return generate_password_hash(password)


def create(email: str, password: str, name: str, role: Role) -> User:
    address = normalized_email(email)
    secret = password_hash(password)
    if users.by_email(address) is not None:
        raise AppError(
            "email_taken",
            "Эта почта уже зарегистрирована. Войдите или укажите другую почту.",
            409,
        )
    return users.add(address, secret, name, role)


def register(email: str, password: str, name: str) -> User:
    return create(email, password, name, Role.WAITER)


def login(email: str, password: str) -> User:
    account = users.by_email(email.strip().lower())
    if account is None or not check_password_hash(account.password_hash, password):
        raise BAD_CREDENTIALS
    if not account.is_active:
        raise AppError(
            "account_disabled",
            "Ваша учётная запись отключена. Обратитесь к администратору.",
            403,
        )
    return account


def session_user(user_id: int) -> User | None:
    return users.by_id(user_id)


def rename(account: User, name: str) -> User:
    users.update(account, name=name)
    return account


def change_password(account: User, current: str, new: str) -> None:
    if not check_password_hash(account.password_hash, current):
        raise AppError(
            "bad_password", "Текущий пароль указан неверно. Проверьте его и повторите.", 400
        )
    users.update(account, password_hash=password_hash(new))
