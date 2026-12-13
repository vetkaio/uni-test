from pathlib import Path

from flask import Blueprint, Response, current_app, send_from_directory

from backend.app.errors import AppError, not_found

bp = Blueprint("web", __name__)


@bp.get("/", defaults={"path": ""})
@bp.get("/<path:path>")
def interface(path: str) -> Response:
    if path == "api" or path.startswith("api/"):
        raise not_found("Такого адреса API нет. Обновите страницу.")
    dist = Path(current_app.config["FRONTEND_DIST"])
    if not (dist / "index.html").is_file():
        raise AppError(
            "interface_missing",
            "Интерфейс не собран. Соберите его в папке frontend командой pnpm build "
            "и обновите страницу.",
            404,
        )
    if path and (dist / path).is_file():
        return send_from_directory(dist, path)
    return send_from_directory(dist, "index.html", max_age=0)
