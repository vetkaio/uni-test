import numpy as np
import pandas as pd

from ml.dataset.clean import (
    choose_products,
    clean_receipts,
    daily_net,
    full_grid,
    normalize_article,
    open_days,
    price_to_cents,
)


def receipts() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2021-01-01", "2021-01-01", "2021-01-01", "2021-01-03", "2021-01-03", "x"],
            "ticket_number": [1, 1, 2, 3, 3, 4],
            "article": ["baguette ", "COUPE", "BAGUETTE", "CROISSANT", "BAGUETTE", "BAGUETTE"],
            "Quantity": [3, 1, -1, 2, 1, 1],
            "unit_price": ["0,90 €", "0,00 €", "0,90 €", "1,10 €", "0,95 €", "0,90 €"],
        }
    )


def test_prices_and_names() -> None:
    assert price_to_cents("1,20 €") == 120
    assert price_to_cents("0,9 €") == 90
    assert price_to_cents("abc") is None
    assert normalize_article("  pain  au chocolat ") == "PAIN AU CHOCOLAT"


def test_clean_drops_bad_and_service_rows_and_nets_returns() -> None:
    products, stats = clean_receipts(receipts())
    assert stats.rows_bad == 1
    assert stats.rows_service == 1
    assert stats.rows_returns == 1
    net = daily_net(products)
    first = net[net["day"] == pd.Timestamp("2021-01-01")]
    assert first.set_index("article")["qty"].to_dict() == {"BAGUETTE": 2}


def test_grid_keeps_closed_days_as_zeros() -> None:
    products, _ = clean_receipts(receipts())
    days = pd.date_range("2021-01-01", "2021-01-03")
    is_open = open_days(products, days)
    assert is_open.tolist() == [True, False, True]
    net = daily_net(products)
    articles = choose_products(net, days, is_open)
    assert articles == ["BAGUETTE"]
    grid = full_grid(net, days, articles)
    assert grid.ravel().tolist() == [2, 0, 1]
    assert grid.dtype == np.int64
