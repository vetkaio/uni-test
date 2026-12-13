import csv
import json
import re
from datetime import date
from pathlib import Path

from flask import current_app

from backend.app.errors import AppError

PLOT_NAME = re.compile(r"^[a-z_]+\.png$")
MODEL_MISSING = AppError(
    "model_missing",
    "Модель прогноза ещё не обучена. Администратору нужно запустить обучение "
    "на странице «Обучение модели» и дождаться его окончания.",
    404,
)

type Number = int | float


def folder() -> Path:
    return Path(current_app.config["ARTIFACTS_DIR"])


def _number(value: str) -> Number:
    parsed = float(value)
    return int(parsed) if parsed.is_integer() else parsed


def _broken(name: str, error: Exception) -> AppError:
    current_app.logger.error("Файл %s не читается: %s", name, error)
    return AppError(
        "model_broken",
        f"Файл результатов обучения {name} повреждён. "
        "Администратору нужно запустить обучение заново.",
        503,
    )


def _rows(name: str) -> list[dict[str, str]] | None:
    path = folder() / name
    if not path.is_file():
        return None
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def metrics() -> dict[str, object]:
    path = folder() / "metrics.json"
    if not path.is_file():
        raise MODEL_MISSING
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise _broken("metrics.json", error) from error
    if not isinstance(data, dict):
        raise _broken("metrics.json", ValueError("не объект"))
    return data


def forecast_rows() -> list[tuple[date, str, Number]] | None:
    rows = _rows("forecast.csv")
    if rows is None:
        return None
    try:
        return [(date.fromisoformat(r["day"]), r["code"], _number(r["qty"])) for r in rows]
    except (KeyError, ValueError, TypeError) as error:
        raise _broken("forecast.csv", error) from error


def backtest_rows(code: str) -> list[dict[str, object]]:
    rows = _rows("backtest.csv")
    if rows is None:
        raise MODEL_MISSING
    try:
        return [
            {
                "day": date.fromisoformat(row["day"]).isoformat(),
                "actual": _number(row["actual"]),
                "gru": _number(row["gru"]),
                "naive_week": _number(row["naive_week"]),
                "moving_average": _number(row["moving_average"]),
            }
            for row in rows
            if row["code"] == code
        ]
    except (KeyError, ValueError, TypeError) as error:
        raise _broken("backtest.csv", error) from error


def plot_names() -> list[str]:
    plots = folder() / "plots"
    if not plots.is_dir():
        return []
    return sorted(
        path.name for path in plots.iterdir() if path.is_file() and PLOT_NAME.match(path.name)
    )


def plot_path(name: str) -> Path:
    path = folder() / "plots" / name
    if not PLOT_NAME.match(name) or not path.is_file():
        raise AppError("not_found", "График не найден. Обучите модель заново.", 404)
    return path
