from flask import Blueprint, Response, jsonify

from backend.app import auth
from backend.app.enums import Role
from backend.app.services import system

bp = Blueprint("system", __name__, url_prefix="/api/system")


@bp.get("")
@auth.roles_required(Role.ADMIN)
def status() -> Response:
    return jsonify(system.status())
