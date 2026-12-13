from flask import Blueprint, Response, jsonify

from backend.app import auth, payload, wire
from backend.app.services import accounts

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.post("/register")
def register() -> Response:
    data = payload.body()
    account = accounts.register(
        payload.text(data, "email", "Почта", 254),
        payload.raw_text(data, "password", "Пароль"),
        payload.text(data, "name", "Имя", 100),
    )
    auth.sign_in(account)
    return jsonify(user=wire.user(account))


@bp.post("/login")
def login() -> Response:
    data = payload.body()
    account = accounts.login(
        payload.text(data, "email", "Почта", 254), payload.raw_text(data, "password", "Пароль")
    )
    auth.sign_in(account)
    return jsonify(user=wire.user(account))


@bp.post("/logout")
@auth.login_required
def logout() -> Response:
    auth.sign_out()
    return jsonify({})
