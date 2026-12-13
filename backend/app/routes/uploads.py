from flask import Blueprint, Response, jsonify, request, send_file

from backend.app import auth, wire
from backend.app.enums import Role
from backend.app.errors import AppError
from backend.app.services import uploads

bp = Blueprint("uploads", __name__, url_prefix="/api/uploads")


@bp.post("")
@auth.roles_required(Role.ADMIN)
def upload() -> Response:
    sent = request.files.get("file")
    if sent is None or not sent.filename:
        raise AppError("file_required", "Выберите файл CSV для загрузки.", 400)
    entry = uploads.accept(auth.user(), sent.filename, sent.read())
    return jsonify(upload=wire.upload(entry))


@bp.get("")
@auth.roles_required(Role.ADMIN)
def everything() -> Response:
    return jsonify(uploads=[wire.upload(entry) for entry in uploads.everything()])


@bp.get("/<int:upload_id>/file")
@auth.roles_required(Role.ADMIN)
def download(upload_id: int) -> Response:
    path, filename = uploads.file(upload_id)
    return send_file(path, mimetype="text/csv", as_attachment=True, download_name=filename)
