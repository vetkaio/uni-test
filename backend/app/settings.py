import os
from collections.abc import Mapping
from datetime import timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REQUIRED = ("SECRET_KEY", "DATABASE_URL")


def load_env_file(path: Path) -> None:
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def _database_url(url: str | None) -> str | None:
    if url is None:
        return None
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix) :]
    return url


def build(debug: bool, overrides: Mapping[str, object]) -> dict[str, object]:
    settings: dict[str, object] = {
        "SECRET_KEY": os.environ.get("SECRET_KEY"),
        "DATABASE_URL": _database_url(os.environ.get("DATABASE_URL")),
        "PROJECT_ROOT": PROJECT_ROOT,
        "DATA_DIR": PROJECT_ROOT / "ml" / "data",
        "ARTIFACTS_DIR": PROJECT_ROOT / "ml" / "artifacts",
        "FRONTEND_DIST": PROJECT_ROOT / "frontend" / "dist",
        "UPLOADS_DIR": PROJECT_ROOT / "data" / "uploads",
        "DOCUMENTS_DIR": PROJECT_ROOT / "data" / "documents",
        "SCHEMA_FILE": PROJECT_ROOT / "data" / "schema.sql",
        "MAX_CONTENT_LENGTH": 5 * 1024 * 1024 + 64 * 1024,
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": not debug,
        "PERMANENT_SESSION_LIFETIME": timedelta(days=7),
    }
    settings.update(overrides)
    missing = [key for key in REQUIRED if not settings.get(key)]
    if missing:
        raise SystemExit(
            "Сервер не запущен: не заданы переменные окружения "
            + ", ".join(missing)
            + ". Запустите приложение командой python main.py "
            "или задайте их в окружении сервера."
        )
    return settings
