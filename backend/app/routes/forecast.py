from flask import Blueprint, Response, jsonify, send_file

from backend.app import auth, payload, wire
from backend.app.enums import Role
from backend.app.services import artifacts, data, forecast, training

bp = Blueprint("forecast", __name__, url_prefix="/api")


@bp.get("/forecast/overview")
def overview() -> Response:
    return jsonify(forecast.overview())


@bp.get("/forecast")
def item_forecast() -> Response:
    return jsonify(forecast.item_forecast(payload.query_id("item_id", "item_id")))


@bp.get("/metrics")
def metrics() -> Response:
    return jsonify(forecast.metrics())


@bp.get("/plots/<name>")
def plot(name: str) -> Response:
    return send_file(artifacts.plot_path(name), mimetype="image/png", max_age=60)


@bp.get("/data")
def passport() -> Response:
    return jsonify(data.passport())


@bp.post("/train")
@auth.roles_required(Role.ADMIN)
def train() -> Response:
    training.start(auth.user())
    return jsonify(started=True)


@bp.get("/train/status")
@auth.roles_required(Role.ADMIN)
def train_status() -> Response:
    return jsonify(training.status())


@bp.get("/train/runs")
@auth.roles_required(Role.ADMIN)
def train_runs() -> Response:
    return jsonify(runs=[wire.training_run(run) for run in training.runs()])
