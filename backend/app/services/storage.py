import secrets
from pathlib import Path

from backend.app.errors import not_found


def save(folder: Path, suffix: str, content: bytes) -> str:
    folder.mkdir(parents=True, exist_ok=True)
    name = secrets.token_hex(16) + suffix
    (folder / name).write_bytes(content)
    return name


def discard(folder: Path, name: str) -> None:
    (folder / name).unlink(missing_ok=True)


def existing(folder: Path, name: str) -> Path:
    path = folder / name
    if not path.is_file():
        raise not_found("Файл не найден на сервере. Создайте или загрузите его заново.")
    return path
