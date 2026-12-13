from flask import Flask
from flask.testing import FlaskClient

from backend.app.clock import today


def _open(client: FlaskClient) -> int:
    response = client.post(
        "/api/orders",
        json={"table_no": 3, "channel": "hall", "lines": [{"item_id": 1, "qty": 2}]},
    )
    return response.get_json()["order"]["id"]


def _today_sales(client: FlaskClient) -> dict:
    day = today().isoformat()
    return client.get(f"/api/reports/summary?from={day}&to={day}").get_json()


def test_total_is_sum_of_lines_and_price_is_frozen(waiter: FlaskClient, admin: FlaskClient) -> None:
    order_id = _open(waiter)
    admin.patch("/api/menu/items/1", json={"price_cents": 500})
    order = waiter.post(f"/api/orders/{order_id}/lines", json={"item_id": 1, "qty": 1}).get_json()
    prices = [line["unit_price_cents"] for line in order["order"]["lines"]]
    assert prices == [120, 500]
    assert order["order"]["total_cents"] == 2 * 120 + 500


def test_close_writes_daily_sales_once(waiter: FlaskClient, admin: FlaskClient) -> None:
    order_id = _open(waiter)
    waiter.post(f"/api/orders/{order_id}/lines", json={"item_id": 2, "qty": 3})
    closed = waiter.post(f"/api/orders/{order_id}/close", json={"payment_method": "cash"})
    assert closed.get_json()["order"]["status"] == "closed"
    assert closed.get_json()["order"]["closed_at"] is not None
    again = waiter.post(f"/api/orders/{order_id}/close", json={"payment_method": "card"})
    assert again.status_code == 409
    second = _open(waiter)
    waiter.post(f"/api/orders/{second}/close", json={"payment_method": "card"})
    report = _today_sales(admin)
    assert report["revenue_cents"] == 2 * 120 + 3 * 130 + 2 * 120
    assert report["qty"] == 7
    assert admin.get("/api/dashboard").get_json()["revenue_cents"] == report["revenue_cents"]


def test_empty_order_cannot_be_closed(waiter: FlaskClient) -> None:
    order_id = _open(waiter)
    line_id = waiter.get(f"/api/orders/{order_id}").get_json()["order"]["lines"][0]["id"]
    emptied = waiter.delete(f"/api/orders/{order_id}/lines/{line_id}")
    assert emptied.get_json()["order"]["total_cents"] == 0
    refused = waiter.post(f"/api/orders/{order_id}/close", json={"payment_method": "cash"})
    assert refused.get_json()["error"]["code"] == "order_empty"


def test_inactive_dish_cannot_be_ordered(
    app: Flask, waiter: FlaskClient, admin: FlaskClient
) -> None:
    admin.patch("/api/menu/items/2", json={"is_active": False})
    order_id = _open(waiter)
    refused = waiter.post(f"/api/orders/{order_id}/lines", json={"item_id": 2, "qty": 1})
    assert refused.status_code == 409


def test_closed_order_takes_no_lines(waiter: FlaskClient) -> None:
    order_id = _open(waiter)
    waiter.post(f"/api/orders/{order_id}/close", json={"payment_method": "cash"})
    refused = waiter.post(f"/api/orders/{order_id}/lines", json={"item_id": 1, "qty": 1})
    assert refused.get_json()["error"]["code"] == "order_not_open"
