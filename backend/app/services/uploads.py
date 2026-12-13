import csv
import io
from datetime import date
from pathlib import Path

from flask import current_app

from backend.app.clock import today
from backend.app.errors import AppError, not_found
from backend.app.models import Upload, User
from backend.app.repos import daily_sales, menu_items, uploads
from backend.app.services import storage

MAX_BYTES = 5 * 1024 * 1024
MAX_QTY = 100_000
HEADER = ["day", "code", "qty"]


def _refuse(message: str) -> AppError:
    return AppError("upload_invalid", message + " Исправьте файл и загрузите его снова.", 400)


def _folder() -> Path:
    return Path(current_app.config["UPLOADS_DIR"])


def _parse(content: bytes) -> list[tuple[date, str, int]]:
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise _refuse("Файл не в кодировке UTF-8.") from error
    reader = csv.reader(io.StringIO(text))
    header = next(reader, None)
    if header is None or [cell.strip() for cell in header] != HEADER:
        raise _refuse("Первая строка файла должна быть заголовком day,code,qty.")
    known = menu_items.by_codes()
    seen: dict[tuple[date, str], int] = {}
    rows = []
    for number, cells in enumerate(reader, start=2):
        if not cells:
            continue
        if len(cells) != 3:
            raise _refuse(f"Строка {number}: нужны три значения — day, code, qty.")
        raw_day, code, raw_qty = (cell.strip() for cell in cells)
        try:
            day = date.fromisoformat(raw_day)
        except ValueError as error:
            raise _refuse(f"Строка {number}: дата «{raw_day}» не в виде ГГГГ-ММ-ДД.") from error
        if day > today():
            raise _refuse(f"Строка {number}: дата {raw_day} ещё не наступила.")
        if code not in known:
            raise _refuse(f"Строка {number}: блюда с кодом «{code}» нет в меню.")
        if not raw_qty.isdigit() or int(raw_qty) > MAX_QTY:
            raise _refuse(
                f"Строка {number}: количество «{raw_qty}» должно быть целым числом "
                f"от 0 до {MAX_QTY}."
            )
        if (day, code) in seen:
            raise _refuse(f"Строка {number} повторяет день и блюдо строки {seen[(day, code)]}.")
        seen[(day, code)] = number
        rows.append((day, code, int(raw_qty)))
    if not rows:
        raise _refuse("В файле нет строк с продажами.")
    return rows


def accept(uploader: User, filename: str, content: bytes) -> Upload:
    if not filename.lower().endswith(".csv"):
        raise _refuse("Можно загрузить только файл .csv.")
    if not content:
        raise _refuse("Файл пустой.")
    if len(content) > MAX_BYTES:
        raise _refuse("Файл больше 5 МБ.")
    rows = _parse(content)
    dishes = menu_items.by_codes()
    stored = storage.save(_folder(), ".csv", content)
    try:
        daily_sales.replace_many(
            [(day, dishes[code].id, qty, qty * dishes[code].price_cents) for day, code, qty in rows]
        )
        return uploads.add(filename[:255], stored, len(content), len(rows), uploader.id)
    except Exception:
        storage.discard(_folder(), stored)
        raise


def everything() -> list[Upload]:
    return uploads.newest_first()


def file(upload_id: int) -> tuple[Path, str]:
    entry = uploads.by_id(upload_id)
    if entry is None:
        raise not_found("Загрузка не найдена. Обновите список загрузок.")
    return storage.existing(_folder(), entry.stored_name), entry.filename
