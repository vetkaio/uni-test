import csv
import json
from datetime import date
from pathlib import Path

from flask import current_app

from backend.app.errors import AppError

PREPARE_COMMAND = "python main.py data"
SOURCE_KEYS = ("name", "url", "license", "currency")


def _path(name: str) -> Path:
    path = Path(current_app.config["DATA_DIR"]) / name
    if not path.is_file():
        raise AppError(
            "data_missing",
            f"Файл ml/data/{name} не найден. Подготовьте данные командой: {PREPARE_COMMAND}",
            404,
        )
    return path


def _broken(name: str, detail: str) -> AppError:
    return AppError(
        "data_broken",
        f"Файл ml/data/{name} повреждён ({detail}). Подготовьте данные заново: {PREPARE_COMMAND}",
        409,
    )


def menu_rows() -> list[tuple[str, str, str, int]]:
    with _path("menu.csv").open(encoding="utf-8", newline="") as handle:
        try:
            return [
                (row["code"], row["name"], row["category"], int(row["price_cents"]))
                for row in csv.DictReader(handle)
            ]
        except (KeyError, ValueError) as error:
            raise _broken("menu.csv", str(error)) from error


def sales_rows() -> list[tuple[date, str, int]]:
    with _path("sales.csv").open(encoding="utf-8", newline="") as handle:
        try:
            return [
                (date.fromisoformat(row["day"]), row["code"], int(row["qty"]))
                for row in csv.DictReader(handle)
            ]
        except (KeyError, ValueError) as error:
            raise _broken("sales.csv", str(error)) from error


def source() -> tuple[dict[str, object], date, date]:
    try:
        data = json.loads(_path("source.json").read_text(encoding="utf-8"))
        first, last = (date.fromisoformat(day) for day in data["period"])
        return {key: data[key] for key in SOURCE_KEYS}, first, last
    except (ValueError, KeyError, TypeError) as error:
        raise _broken("source.json", str(error)) from error


def empty_sales() -> AppError:
    return _broken("sales.csv", "нет строк продаж")
