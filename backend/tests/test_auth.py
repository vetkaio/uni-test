from flask import Flask

from backend.app.enums import Role
from backend.tests.conftest import sign_in


def test_register_makes_signed_in_waiter(app: Flask) -> None:
    client = app.test_client()
    response = client.post(
        "/api/auth/register",
        json={"email": "New@Pos.Local", "password": "Secret-2026", "name": "Новый"},
    )
    assert response.get_json()["user"]["role"] == "waiter"
    assert response.get_json()["user"]["email"] == "new@pos.local"
    assert client.get("/api/me").status_code == 200


def test_short_password_and_taken_email_are_refused(app: Flask) -> None:
    client = app.test_client()
    short = client.post(
        "/api/auth/register", json={"email": "a@pos.local", "password": "1234567", "name": "А"}
    )
    assert short.get_json()["error"]["code"] == "weak_password"
    taken = client.post(
        "/api/auth/register",
        json={"email": "admin@pos.local", "password": "Secret-2026", "name": "А"},
    )
    assert taken.status_code == 409


def test_wrong_password_is_refused(app: Flask) -> None:
    response = app.test_client().post(
        "/api/auth/login", json={"email": "admin@pos.local", "password": "wrong-password"}
    )
    assert response.status_code == 401
    assert response.get_json()["error"]["code"] == "bad_credentials"


def test_deactivated_user_loses_session_and_cannot_sign_in(app: Flask) -> None:
    waiter = sign_in(app.test_client(), Role.WAITER)
    admin = sign_in(app.test_client(), Role.ADMIN)
    assert admin.patch("/api/users/3", json={"is_active": False}).status_code == 200
    assert waiter.get("/api/me").get_json()["error"]["code"] == "account_disabled"
    again = app.test_client().post(
        "/api/auth/login", json={"email": "waiter@pos.local", "password": "Waiter-2026"}
    )
    assert again.status_code == 403


def test_admin_cannot_demote_or_disable_self(app: Flask) -> None:
    admin = sign_in(app.test_client(), Role.ADMIN)
    assert admin.patch("/api/users/1", json={"role": "manager"}).status_code == 409
    assert admin.patch("/api/users/1", json={"is_active": False}).status_code == 409
    assert admin.get("/api/me").get_json()["user"]["role"] == "admin"
