from sqlalchemy import func, select

from backend.app.db import session
from backend.app.models import Base


def backend_name() -> str:
    return session().get_bind().dialect.name


def row_counts() -> list[tuple[str, int]]:
    return [
        (table.name, session().scalar(select(func.count()).select_from(table)) or 0)
        for table in Base.metadata.sorted_tables
    ]
