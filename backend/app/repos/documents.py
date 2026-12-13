from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.app.clock import utc_now
from backend.app.db import session
from backend.app.enums import DocumentFormat, DocumentKind
from backend.app.models import Document


def by_id(document_id: int) -> Document | None:
    return session().get(Document, document_id)


def newest_first() -> list[Document]:
    query = (
        select(Document)
        .options(selectinload(Document.creator))
        .order_by(Document.created_at.desc(), Document.id.desc())
    )
    return list(session().scalars(query))


def add(
    kind: DocumentKind,
    file_format: DocumentFormat,
    title: str,
    stored_name: str,
    size_bytes: int,
    created_by: int,
) -> Document:
    entry = Document(
        kind=kind,
        format=file_format,
        title=title,
        stored_name=stored_name,
        size_bytes=size_bytes,
        created_by=created_by,
        created_at=utc_now(),
    )
    session().add(entry)
    session().flush()
    return entry
