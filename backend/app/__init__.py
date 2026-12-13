from collections.abc import Mapping

from flask import Flask

from backend.app import cli, db, errors, payload, settings
from backend.app.routes import (
    auth,
    documents,
    feedback,
    forecast,
    me,
    menu,
    orders,
    reports,
    system,
    uploads,
    users,
    web,
)


def create_app(config: Mapping[str, object] | None = None) -> Flask:
    settings.load_env_file(settings.PROJECT_ROOT / ".env")
    app = Flask(__name__, static_folder=None)
    app.config.update(settings.build(app.debug, config or {}))
    app.json.sort_keys = False
    app.json.ensure_ascii = False
    db.init_app(app)
    errors.init_app(app)
    app.before_request(payload.require_json_writes)
    for module in (
        auth,
        me,
        menu,
        orders,
        reports,
        forecast,
        users,
        feedback,
        uploads,
        documents,
        system,
        web,
    ):
        app.register_blueprint(module.bp)
    cli.init_app(app)
    return app
