import re
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ml.dataset.catalog import is_service

TOP_PRODUCTS = 28
MIN_OPEN_SHARE = 0.75
EDGE_DAYS = 31
PRICE_DAYS = 30
PRICE_PATTERN = re.compile(r"^\s*(\d+)(?:[.,](\d{1,2}))?\s*€?\s*$")


@dataclass(frozen=True)
class CleanStats:
    rows_raw: int
    rows_bad: int
    rows_service: int
    rows_returns: int
    rows_clean: int


def normalize_article(name: str) -> str:
    return " ".join(str(name).upper().split())


def price_to_cents(text: str) -> int | None:
    match = PRICE_PATTERN.match(str(text))
    if match is None:
        return None
    whole, fraction = match.group(1), (match.group(2) or "0").ljust(2, "0")
    return int(whole) * 100 + int(fraction)


def clean_receipts(raw: pd.DataFrame) -> tuple[pd.DataFrame, CleanStats]:
    frame = pd.DataFrame(
        {
            "day": pd.to_datetime(raw["date"], errors="coerce"),
            "article": raw["article"].map(normalize_article),
            "qty": pd.to_numeric(raw["Quantity"], errors="coerce"),
            "price_cents": raw["unit_price"].map(price_to_cents).astype("Int64"),
        }
    )
    bad = (
        frame["day"].isna()
        | frame["qty"].isna()
        | (frame["qty"] == 0)
        | (frame["qty"] % 1 != 0)
        | frame["price_cents"].isna()
        | (frame["article"] == "")
    )
    good = frame[~bad]
    service = good["article"].map(is_service) | (good["price_cents"] == 0)
    products = good[~service].copy()
    products["qty"] = products["qty"].astype(np.int64)
    products["price_cents"] = products["price_cents"].astype(np.int64)
    stats = CleanStats(
        rows_raw=len(raw),
        rows_bad=int(bad.sum()),
        rows_service=int(service.sum()),
        rows_returns=int((products["qty"] < 0).sum()),
        rows_clean=len(products),
    )
    return products.reset_index(drop=True), stats


def daily_net(products: pd.DataFrame) -> pd.DataFrame:
    net = products.groupby(["day", "article"], as_index=False)["qty"].sum()
    if bool((net["qty"] < 0).any()):
        raise ValueError(
            "Возвратов за день больше, чем продаж: данные противоречивы. "
            "Скачайте исходный архив заново и повторите подготовку."
        )
    return net


def open_days(products: pd.DataFrame, days: pd.DatetimeIndex) -> np.ndarray:
    return days.isin(pd.DatetimeIndex(products["day"].unique()))


def choose_products(net: pd.DataFrame, days: pd.DatetimeIndex, is_open: np.ndarray) -> list[str]:
    sold = net[net["qty"] > 0]
    summary = sold.groupby("article").agg(
        total=("qty", "sum"), days=("day", "nunique"), first=("day", "min"), last=("day", "max")
    )
    full = summary[
        (summary["first"] < days[0] + pd.Timedelta(days=EDGE_DAYS))
        & (summary["last"] > days[-1] - pd.Timedelta(days=EDGE_DAYS))
        & (summary["days"] >= MIN_OPEN_SHARE * int(is_open.sum()))
    ]
    ordered = full.sort_values(["total", "days"], ascending=False, kind="stable")
    return ordered.index[:TOP_PRODUCTS].tolist()


def full_grid(net: pd.DataFrame, days: pd.DatetimeIndex, articles: list[str]) -> np.ndarray:
    table = net[net["article"].isin(articles)].pivot(index="day", columns="article", values="qty")
    table = table.reindex(index=days, columns=articles).fillna(0)
    return table.to_numpy(dtype=np.int64)


def last_prices(products: pd.DataFrame, articles: list[str]) -> list[int]:
    prices = []
    for article in articles:
        rows = products[(products["article"] == article) & (products["qty"] > 0)]
        recent = rows[rows["day"] > rows["day"].max() - pd.Timedelta(days=PRICE_DAYS)]
        prices.append(int(recent["price_cents"].mode().iloc[0]))
    return prices
