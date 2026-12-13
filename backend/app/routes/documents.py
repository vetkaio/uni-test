from datetime import date

from flask import Blueprint, Response, jsonify, send_file

from backend.app import auth, payload, wire
from backend.app.enums import DocumentFormat, DocumentKind, Role
from backend.app.errors import AppError
from backend.app.services import documents

bp = Blueprint("documents", __name__, url_prefix="/api/documents")
EDITORS = (Role.ADMIN, Role.MANAGER)


def _day(data: dict[str, object], key: str) -> date | None:
    value = data.get(key)
    if value is None:
        return None
    try:
        return date.fromisoformat(str(value))
    except ValueError as error:
        raise AppError(
            "invalid_date", f"Поле «{key}» должно быть датой вида ГГГГ-ММ-ДД.", 400
        ) from error


@bp.post("")
@auth.roles_required(*EDITORS)
def create() -> Response:
    data = payload.body()
    entry = documents.create(
        auth.user(),
        payload.choice(data, "kind", "Вид документа", DocumentKind),
        payload.choice(data, "format", "Формат", DocumentFormat),
        _day(data, "from"),
        _day(data, "to"),
    )
    return jsonify(document=wire.document(entry))


@bp.get("")
@auth.roles_required(*EDITORS)
def everything() -> Response:
    return jsonify(documents=[wire.document(entry) for entry in documents.everything()])


@bp.get("/<int:document_id>/file")
@auth.roles_required(*EDITORS)
def download(document_id: int) -> Response:
    path, filename = documents.file(document_id)
    return send_file(path, as_attachment=True, download_name=filename)
