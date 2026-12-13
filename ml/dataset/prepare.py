import json
from pathlib import Path

import numpy as np
import pandas as pd

from ml.dataset.catalog import product_for
from ml.dataset.clean import (
    choose_products,
    clean_receipts,
    daily_net,
    full_grid,
    last_prices,
    open_days,
)
from ml.dataset.download import (
    RAW_FILE,
    SOURCE_LICENSE,
    SOURCE_NAME,
    SOURCE_PAGE,
    SOURCE_URL,
    download,
    read_receipt,
)
from ml.features.split import split_days

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
CURRENCY = "EUR"


def iso(day: pd.Timestamp) -> str:
    return day.strftime("%Y-%m-%d")


def sales_frame(days: pd.DatetimeIndex, codes: list[str], qty: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "day": np.repeat(days.strftime("%Y-%m-%d").to_numpy(), len(codes)),
            "code": np.tile(codes, len(days)),
            "qty": qty.reshape(-1),
        }
    )


def write_csv(path: Path, frame: pd.DataFrame) -> None:
    frame.to_csv(path, index=False, lineterminator="\n")


def prepare(raw_file: Path = RAW_FILE, folder: Path = DATA_DIR) -> dict[str, object]:
    if not raw_file.exists():
        raise FileNotFoundError(
            f"Нет исходного архива {raw_file}. "
            "Скачайте его: .venv/bin/python -m ml.dataset.download"
        )
    receipt = read_receipt()
    raw = pd.read_csv(raw_file, compression="zip")
    products, stats = clean_receipts(raw)
    days = pd.date_range(products["day"].min(), products["day"].max(), freq="D")
    is_open = open_days(products, days)
    net = daily_net(products)
    articles = choose_products(net, days, is_open)
    catalog = [product_for(article) for article in articles]
    codes = [product.code for product in catalog]
    qty = full_grid(net, days, articles)
    menu = pd.DataFrame(
        {
            "code": codes,
            "name": [product.name for product in catalog],
            "category": [product.category for product in catalog],
            "price_cents": last_prices(products, articles),
        }
    )
    sales = sales_frame(days, codes, qty)
    write_csv(folder / "menu.csv", menu)
    write_csv(folder / "sales.csv", sales)
    calendar = pd.DataFrame(
        {"day": days.strftime("%Y-%m-%d"), "closed": (~is_open).astype(np.int64)}
    )
    write_csv(folder / "days.csv", calendar)
    split = split_days(len(days))
    for name, part in (
        ("train", split.train),
        ("validation", split.validation),
        ("test", split.test),
    ):
        write_csv(folder / f"{name}.csv", sales_frame(days[part], codes, qty[part]))
    source = {
        "name": SOURCE_NAME,
        "page": SOURCE_PAGE,
        "url": SOURCE_URL,
        "license": SOURCE_LICENSE,
        "raw_file": f"ml/data/raw/{raw_file.name}",
        "sha256": receipt["sha256"],
        "period": [iso(days[0]), iso(days[-1])],
        "days": len(days),
        "closed_days": int((~is_open).sum()),
        "rows_raw": stats.rows_raw,
        "rows_bad": stats.rows_bad,
        "rows_service": stats.rows_service,
        "rows_returns": stats.rows_returns,
        "rows_clean": stats.rows_clean,
        "products_total": int(products["article"].nunique()),
        "products_kept": len(codes),
        "articles_kept": dict(zip(codes, articles, strict=True)),
        "currency": CURRENCY,
        "price_unit": "cent",
    }
    (folder / "source.json").write_text(
        json.dumps(source, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return source


def main() -> None:
    download()
    source = prepare()
    print(
        f"Готово: {source['products_kept']} товаров из {source['products_total']}, "
        f"{source['days']} дней ({source['period'][0]} — {source['period'][1]}), "
        f"закрыто {source['closed_days']} дней; строк чеков {source['rows_raw']}, "
        f"после очистки {source['rows_clean']}."
    )


if __name__ == "__main__":
    main()
