import enum
from datetime import date

from flask import request

from backend.app.errors import AppError

WRITE_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


def _invalid(message: str) -> AppError:
    return AppError("invalid_field", message, 400)


def require_json_writes() -> None:
    if request.method not in WRITE_METHODS:
        return
    if request.path == "/api/uploads" and request.mimetype == "multipart/form-data":
        return
    has_body = (request.content_length or 0) > 0
    if request.mimetype == "application/json" or (not request.mimetype and not has_body):
        return
    raise AppError(
        "json_required",
        "Сервер принимает изменения только в формате JSON. Обновите страницу и повторите.",
        400,
    )


def body() -> dict[str, object]:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise AppError(
            "bad_json",
            "Тело запроса должно быть JSON-объектом. Обновите страницу и повторите.",
            400,
        )
    return data


def text(data: dict[str, object], key: str, label: str, max_len: int) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise _invalid(f"Заполните поле «{label}».")
    cleaned = value.strip()
    if len(cleaned) > max_len:
        raise _invalid(f"Поле «{label}» длиннее {max_len} символов. Сократите его.")
    return cleaned


def raw_text(data: dict[str, object], key: str, label: str) -> str:
    value = data.get(key)
    if not isinstance(value, str):
        raise _invalid(f"Заполните поле «{label}».")
    return value


def integer(data: dict[str, object], key: str, label: str, low: int, high: int) -> int:
    value = data.get(key)
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise _invalid(f"Поле «{label}» должно быть целым числом от {low} до {high}.")
    return value


def nullable_integer(
    data: dict[str, object], key: str, label: str, low: int, high: int
) -> int | None:
    if key not in data:
        raise _invalid(f"Заполните поле «{label}» (для заказа с собой — null).")
    if data[key] is None:
        return None
    return integer(data, key, label, low, high)


def flag(data: dict[str, object], key: str, label: str) -> bool:
    value = data.get(key)
    if not isinstance(value, bool):
        raise _invalid(f"Поле «{label}» должно быть true или false.")
    return value


def choice[E: enum.StrEnum](data: dict[str, object], key: str, label: str, kind: type[E]) -> E:
    value = data.get(key)
    allowed = [member.value for member in kind]
    if not isinstance(value, str) or value not in allowed:
        raise _invalid(f"Поле «{label}»: допустимые значения — {', '.join(allowed)}.")
    return kind(value)


def items_list(data: dict[str, object], key: str, label: str) -> list[dict[str, object]]:
    value = data.get(key)
    if not isinstance(value, list) or not all(isinstance(entry, dict) for entry in value):
        raise _invalid(f"Поле «{label}» должно быть списком объектов.")
    return value


def query_day(name: str, label: str) -> date | None:
    value = request.args.get(name)
    if value is None:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise AppError(
            "invalid_date", f"Параметр «{label}» должен быть датой вида ГГГГ-ММ-ДД.", 400
        ) from error


def query_choice[E: enum.StrEnum](name: str, label: str, kind: type[E]) -> E | None:
    value = request.args.get(name)
    if value is None:
        return None
    return choice({name: value}, name, label, kind)


def query_id(name: str, label: str) -> int:
    value = request.args.get(name)
    if value is None or not value.isdigit():
        raise _invalid(f"Укажите параметр «{label}» — целое число.")
    return int(value)
