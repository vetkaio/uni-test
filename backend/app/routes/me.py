from flask import Blueprint, Response, jsonify

from backend.app import auth, payload, wire
from backend.app.services import accounts

bp = Blueprint("me", __name__, url_prefix="/api/me")


@bp.get("")
@auth.login_required
def profile() -> Response:
    return jsonify(user=wire.user(auth.user()))


@bp.patch("")
@auth.login_required
def rename() -> Response:
    data = payload.body()
    account = accounts.rename(auth.user(), payload.text(data, "name", "Имя", 100))
    return jsonify(user=wire.user(account))


@bp.post("/password")
@auth.login_required
def change_password() -> Response:
    data = payload.body()
    accounts.change_password(
        auth.user(),
        payload.raw_text(data, "current", "Текущий пароль"),
        payload.raw_text(data, "next", "Новый пароль"),
    )
    return jsonify({})
