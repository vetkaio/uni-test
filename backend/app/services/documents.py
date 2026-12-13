from datetime import date
from pathlib import Path

from flask import current_app

from backend.app.enums import DocumentFormat, DocumentKind
from backend.app.errors import AppError, not_found
from backend.app.models import Document, User
from backend.app.repos import documents
from backend.app.services import document_files, report_content, storage


def _folder() -> Path:
    return Path(current_app.config["DOCUMENTS_DIR"])


def create(
    author: User,
    kind: DocumentKind,
    file_format: DocumentFormat,
    first: date | None,
    last: date | None,
) -> Document:
    if kind == DocumentKind.SALES_REPORT:
        if first is None or last is None:
            raise AppError("period_required", "Укажите начало и конец периода отчёта.", 400)
        report = report_content.sales(first, last)
    else:
        report = report_content.forecast_report()
    render = document_files.xlsx if file_format == DocumentFormat.XLSX else document_files.docx
    content = render(report)
    stored = storage.save(_folder(), f".{file_format.value}", content)
    try:
        return documents.add(kind, file_format, report.title, stored, len(content), author.id)
    except Exception:
        storage.discard(_folder(), stored)
        raise


def everything() -> list[Document]:
    return documents.newest_first()


def file(document_id: int) -> tuple[Path, str]:
    entry = documents.by_id(document_id)
    if entry is None:
        raise not_found("Документ не найден. Обновите список документов.")
    path = storage.existing(_folder(), entry.stored_name)
    return path, f"{entry.title}.{entry.format.value}"
