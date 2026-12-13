from flask.testing import FlaskClient

from backend.app.clock import today
from backend.app.models import Base


def _order(client: FlaskClient, lines: list[dict[str, int]]) -> int:
    created = client.post("/api/orders", json={"table_no": 1, "channel": "hall", "lines": lines})
    assert created.status_code == 200, created.get_json()
    return created.get_json()["order"]["id"]


def test_my_orders_are_only_mine(waiter: FlaskClient, manager: FlaskClient) -> None:
    mine = _order(waiter, [{"item_id": 1, "qty": 2}])
    _order(manager, [{"item_id": 2, "qty": 1}])
    answer = waiter.get("/api/orders/mine").get_json()
    assert [order["id"] for order in answer["orders"]] == [mine]
    assert answer["orders"][0]["total_cents"] == 240
    assert answer["limit"] == 50


def test_team_report_counts_and_sums(
    admin: FlaskClient, waiter: FlaskClient, manager: FlaskClient
) -> None:
    closed = _order(waiter, [{"item_id": 1, "qty": 2}, {"item_id": 2, "qty": 1}])
    assert (
        waiter.post(f"/api/orders/{closed}/close", json={"payment_method": "cash"}).status_code
        == 200
    )
    _order(waiter, [{"item_id": 1, "qty": 5}])
    cancelled = _order(manager, [{"item_id": 2, "qty": 3}])
    assert manager.post(f"/api/orders/{cancelled}/cancel", json={}).status_code == 200
    paid = _order(manager, [{"item_id": 2, "qty": 1}])
    assert (
        manager.post(f"/api/orders/{paid}/close", json={"payment_method": "card"}).status_code
        == 200
    )
    day = today().isoformat()
    report = admin.get(f"/api/reports/team?from={day}&to={day}").get_json()
    rows = {row["role"]: row for row in report["rows"]}
    assert set(rows) == {"admin", "manager", "waiter"}
    assert (rows["waiter"]["open_orders"], rows["waiter"]["closed_orders"]) == (1, 1)
    assert rows["waiter"]["cancelled_orders"] == 0
    assert rows["waiter"]["revenue_cents"] == 2 * 120 + 130
    assert (rows["manager"]["closed_orders"], rows["manager"]["cancelled_orders"]) == (1, 1)
    assert rows["manager"]["revenue_cents"] == 130
    assert rows["admin"]["closed_orders"] == 0
    assert rows["admin"]["revenue_cents"] == 0
    assert report["closed_orders"] == 2
    assert report["revenue_cents"] == 2 * 120 + 130 + 130


def test_team_report_period_rules(admin: FlaskClient) -> None:
    assert admin.get("/api/reports/team?from=2024-01-01").status_code == 400
    assert admin.get("/api/reports/team?from=2024-02-01&to=2024-01-01").status_code == 400
    empty = admin.get("/api/reports/team?from=2024-01-01&to=2024-01-07").get_json()
    assert empty["closed_orders"] == 0
    assert len(empty["rows"]) == 3


def test_system_status_counts_rows(admin: FlaskClient, waiter: FlaskClient) -> None:
    _order(waiter, [{"item_id": 1, "qty": 2}, {"item_id": 2, "qty": 1}])
    status = admin.get("/api/system").get_json()
    rows = {table["name"]: table["rows"] for table in status["tables"]}
    assert set(rows) == set(Base.metadata.tables)
    assert rows["users"] == 3
    assert rows["menu_items"] == 2
    assert rows["orders"] == 1
    assert rows["order_lines"] == 2
    assert status["database"] == "sqlite"
    assert all(
        model["file"].endswith(".pt") and model["size_bytes"] > 0 for model in status["models"]
    )
