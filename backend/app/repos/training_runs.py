from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from backend.app.clock import utc_now
from backend.app.db import session
from backend.app.enums import RunStatus
from backend.app.models import TrainingRun


def running() -> list[TrainingRun]:
    query = select(TrainingRun).where(TrainingRun.status == RunStatus.RUNNING)
    return list(session().scalars(query.with_for_update()))


def newest_first() -> list[TrainingRun]:
    query = (
        select(TrainingRun)
        .options(selectinload(TrainingRun.starter))
        .order_by(TrainingRun.started_at.desc(), TrainingRun.id.desc())
    )
    return list(session().scalars(query))


def latest() -> TrainingRun | None:
    query = select(TrainingRun).order_by(TrainingRun.started_at.desc(), TrainingRun.id.desc())
    return session().scalar(query.limit(1))


def add(pid: int, started_by: int) -> TrainingRun:
    entry = TrainingRun(
        status=RunStatus.RUNNING, pid=pid, started_by=started_by, started_at=utc_now()
    )
    session().add(entry)
    session().flush()
    return entry


def settle(
    entry: TrainingRun, status: RunStatus, finished_at: datetime, message: str | None
) -> None:
    entry.status = status
    entry.finished_at = finished_at
    entry.message = message
    session().flush()
