import hashlib
import json
import urllib.request
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
SOURCE_NAME = "French bakery daily sales (Matthieu Gimbert, Kaggle)"
SOURCE_PAGE = "https://www.kaggle.com/datasets/matthieugimbert/french-bakery-daily-sales"
SOURCE_URL = (
    "https://www.kaggle.com/api/v1/datasets/download/matthieugimbert/french-bakery-daily-sales"
)
SOURCE_LICENSE = "Data files © Original Authors (так указано на странице набора на Kaggle)"
RAW_FILE = RAW_DIR / "french-bakery-daily-sales.zip"
RECEIPT_FILE = RAW_DIR / "download.json"
TIMEOUT_SECONDS = 120


def download(url: str = SOURCE_URL, target: Path = RAW_FILE) -> bool:
    if target.exists():
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_suffix(target.suffix + ".part")
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            partial.write_bytes(response.read())
    except OSError as error:
        partial.unlink(missing_ok=True)
        raise RuntimeError(
            f"Не удалось скачать данные по ссылке {url}: {error}. "
            "Проверьте подключение к интернету и запустите команду снова."
        ) from error
    partial.replace(target)
    receipt = {
        "url": url,
        "bytes": target.stat().st_size,
        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
    }
    RECEIPT_FILE.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return True


def read_receipt() -> dict[str, object]:
    if not RECEIPT_FILE.exists():
        raise FileNotFoundError(
            f"Нет отметки о загрузке {RECEIPT_FILE}. Удалите {RAW_FILE} и скачайте архив заново: "
            ".venv/bin/python -m ml.dataset.download"
        )
    return json.loads(RECEIPT_FILE.read_text(encoding="utf-8"))


def main() -> None:
    if download():
        print(f"Скачан файл {RAW_FILE} ({RAW_FILE.stat().st_size} байт).")
    else:
        print(f"Файл уже есть: {RAW_FILE}. Повторная загрузка не нужна.")


if __name__ == "__main__":
    main()
