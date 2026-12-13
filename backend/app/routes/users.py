from flask import Blueprint, Response, jsonify

from backend.app import auth, payload, wire
from backend.app.enums import Role
from backend.app.services import staff

bp = Blueprint("users", __name__, url_prefix="/api/users")


@bp.get("")
@auth.roles_required(Role.ADMIN)
def everyone() -> Response:
    return jsonify(users=[wire.user(account) for account in staff.everyone()])


@bp.post("")
@auth.roles_required(Role.ADMIN)
def create() -> Response:
    data = payload.body()
    account = staff.create(
        payload.text(data, "email", "Почта", 254),
        payload.raw_text(data, "password", "Пароль"),
        payload.text(data, "name", "Имя", 100),
        payload.choice(data, "role", "Роль", Role),
    )
    return jsonify(user=wire.user(account))


@bp.patch("/<int:user_id>")
@auth.roles_required(Role.ADMIN)
def update(user_id: int) -> Response:
    data = payload.body()
    account = staff.update(
        auth.user(),
        user_id,
        payload.text(data, "name", "Имя", 100) if "name" in data else None,
        payload.choice(data, "role", "Роль", Role) if "role" in data else None,
        payload.flag(data, "is_active", "Активен") if "is_active" in data else None,
    )
    return jsonify(user=wire.user(account))
