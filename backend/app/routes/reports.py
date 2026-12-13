from flask import Blueprint, Response, jsonify

from backend.app import auth, payload
from backend.app.enums import Role
from backend.app.services import reports

bp = Blueprint("reports", __name__, url_prefix="/api")


@bp.get("/dashboard")
@auth.login_required
def dashboard() -> Response:
    return jsonify(reports.dashboard())


@bp.get("/reports/summary")
@auth.roles_required(Role.ADMIN, Role.MANAGER)
def summary() -> Response:
    return jsonify(
        reports.summary(payload.query_day("from", "from"), payload.query_day("to", "to"))
    )


@bp.get("/reports/team")
@auth.roles_required(Role.ADMIN)
def team() -> Response:
    return jsonify(reports.team(payload.query_day("from", "from"), payload.query_day("to", "to")))
