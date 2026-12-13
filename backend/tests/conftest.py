from collections.abc import Iterator
from pathlib import Path

import pytest
from flask import Flask
from flask.testing import FlaskClient

from backend.app import create_app, db
from backend.app.enums import Role
from backend.app.models import Base
from backend.app.repos import categories, menu_items
from backend.app.services import accounts

PASSWORDS = {Role.ADMIN: "Admin-2026", Role.MANAGER: "Manager-2026", Role.WAITER: "Waiter-2026"}


@pytest.fixture(scope="session")
def app(tmp_path_factory: pytest.TempPathFactory) -> Flask:
    folder = tmp_path_factory.mktemp("db")
    return create_app(
        {
            "SECRET_KEY": "test",
            "DATABASE_URL": f"sqlite:///{folder / 'test.db'}",
            "SESSION_COOKIE_SECURE": False,
            "TESTING": True,
            "ARTIFACTS_DIR": folder / "artifacts",
            "FRONTEND_DIST": folder / "dist",
        }
    )


@pytest.fixture(autouse=True)
def fresh_db(app: Flask, tmp_path: Path) -> Iterator[None]:
    app.config["ARTIFACTS_DIR"] = tmp_path / "artifacts"
    app.config["UPLOADS_DIR"] = tmp_path / "uploads"
    app.config["DOCUMENTS_DIR"] = tmp_path / "documents"
    app.config["DATA_DIR"] = tmp_path / "data"
    with app.app_context():
        engine = app.extensions["db_engine"]
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        for role, password in PASSWORDS.items():
            accounts.create(f"{role.value}@pos.local", password, role.value, role)
        group = categories.add("Выпечка")
        menu_items.add("croissant", group.id, "Круассан", 120)
        menu_items.add("baguette", group.id, "Багет", 130)
        db.commit()
    yield


def sign_in(client: FlaskClient, role: Role) -> FlaskClient:
    response = client.post(
        "/api/auth/login",
        json={"email": f"{role.value}@pos.local", "password": PASSWORDS[role]},
    )
    assert response.status_code == 200
    return client


@pytest.fixture
def anon(app: Flask) -> FlaskClient:
    return app.test_client()


@pytest.fixture
def admin(app: Flask) -> FlaskClient:
    return sign_in(app.test_client(), Role.ADMIN)


@pytest.fixture
def manager(app: Flask) -> FlaskClient:
    return sign_in(app.test_client(), Role.MANAGER)


@pytest.fixture
def waiter(app: Flask) -> FlaskClient:
    return sign_in(app.test_client(), Role.WAITER)
