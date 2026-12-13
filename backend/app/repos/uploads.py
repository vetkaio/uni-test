from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.app.clock import utc_now
from backend.app.db import session
from backend.app.models import Upload


def by_id(upload_id: int) -> Upload | None:
    return session().get(Upload, upload_id)


def newest_first() -> list[Upload]:
    query = (
        select(Upload)
        .options(selectinload(Upload.uploader))
        .order_by(Upload.created_at.desc(), Upload.id.desc())
    )
    return list(session().scalars(query))


def add(filename: str, stored_name: str, size_bytes: int, rows: int, uploaded_by: int) -> Upload:
    entry = Upload(
        filename=filename,
        stored_name=stored_name,
        size_bytes=size_bytes,
        rows=rows,
        uploaded_by=uploaded_by,
        created_at=utc_now(),
    )
    session().add(entry)
    session().flush()
    return entry
