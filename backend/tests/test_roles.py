import pytest
from flask import Flask

from backend.app.enums import Role
from backend.tests.conftest import sign_in

ALL = ("anon", Role.WAITER, Role.MANAGER, Role.ADMIN)
CASES = [
    ("GET", "/api/me", None, {Role.WAITER, Role.MANAGER, Role.ADMIN}),
    ("GET", "/api/menu", None, set(ALL)),
    ("GET", "/api/menu/items/1", None, set(ALL)),
    ("POST", "/api/menu/categories", {"name": "Хлеб"}, {Role.MANAGER, Role.ADMIN}),
    ("PATCH", "/api/menu/categories/1", {"name": "Сдоба"}, {Role.MANAGER, Role.ADMIN}),
    (
        "POST",
        "/api/menu/items",
        {"category_id": 1, "name": "Эклер", "price_cents": 200},
        {Role.MANAGER, Role.ADMIN},
    ),
    ("PATCH", "/api/menu/items/1", {"price_cents": 150}, {Role.MANAGER, Role.ADMIN}),
    ("GET", "/api/orders", None, {Role.WAITER, Role.MANAGER, Role.ADMIN}),
    (
        "POST",
        "/api/orders",
        {"table_no": 1, "channel": "hall", "lines": []},
        {Role.WAITER, Role.MANAGER, Role.ADMIN},
    ),
    ("GET", "/api/orders/mine", None, {Role.WAITER, Role.MANAGER, Role.ADMIN}),
    ("GET", "/api/dashboard", None, {Role.WAITER, Role.MANAGER, Role.ADMIN}),
    (
        "GET",
        "/api/reports/summary?from=2024-01-01&to=2024-01-07",
        None,
        {Role.MANAGER, Role.ADMIN},
    ),
    ("GET", "/api/reports/team?from=2024-01-01&to=2024-01-07", None, {Role.ADMIN}),
    ("GET", "/api/system", None, {Role.ADMIN}),
    ("GET", "/api/uploads", None, {Role.ADMIN}),
    ("GET", "/api/users", None, {Role.ADMIN}),
    (
        "POST",
        "/api/users",
        {"email": "new@pos.local", "password": "Secret-2026", "name": "Новый", "role": "waiter"},
        {Role.ADMIN},
    ),
    ("PATCH", "/api/users/3", {"name": "Официант 2"}, {Role.ADMIN}),
    ("GET", "/api/feedback", None, {Role.MANAGER, Role.ADMIN}),
    ("GET", "/api/feedback/mine", None, {Role.WAITER, Role.MANAGER, Role.ADMIN}),
    ("GET", "/api/train/status", None, {Role.ADMIN}),
    ("GET", "/api/train/runs", None, {Role.ADMIN}),
]


@pytest.mark.parametrize(("method", "path", "body", "allowed"), CASES)
@pytest.mark.parametrize("who", ALL)
def test_role_matrix(
    app: Flask, method: str, path: str, body: dict | None, allowed: set, who: object
) -> None:
    client = app.test_client()
    if who != "anon":
        sign_in(client, who)
    response = client.open(path, method=method, json=body)
    if who in allowed:
        assert response.status_code == 200, response.get_json()
    elif who == "anon":
        assert response.status_code == 401
    else:
        assert response.status_code == 403
        assert response.get_json()["error"]["code"] == "forbidden"


def test_cancel_is_for_admin_and_manager(app: Flask) -> None:
    waiter = sign_in(app.test_client(), Role.WAITER)
    created = waiter.post("/api/orders", json={"table_no": 2, "channel": "hall", "lines": []})
    order_id = created.get_json()["order"]["id"]
    assert waiter.post(f"/api/orders/{order_id}/cancel", json={}).status_code == 403
    manager = sign_in(app.test_client(), Role.MANAGER)
    cancelled = manager.post(f"/api/orders/{order_id}/cancel", json={})
    assert cancelled.get_json()["order"]["status"] == "cancelled"
    assert manager.post(f"/api/orders/{order_id}/cancel", json={}).status_code == 409


def test_anonymous_menu_hides_inactive(app: Flask) -> None:
    admin = sign_in(app.test_client(), Role.ADMIN)
    admin.patch("/api/menu/items/2", json={"is_active": False})
    names = [
        item["name"]
        for group in app.test_client().get("/api/menu").get_json()["categories"]
        for item in group["items"]
    ]
    assert names == ["Круассан"]
    admin_names = [
        item["name"]
        for group in admin.get("/api/menu").get_json()["categories"]
        for item in group["items"]
    ]
    assert sorted(admin_names) == ["Багет", "Круассан"]


def test_write_without_json_is_refused(app: Flask) -> None:
    admin = sign_in(app.test_client(), Role.ADMIN)
    response = admin.post("/api/menu/categories", data={"name": "Хлеб"})
    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "json_required"
