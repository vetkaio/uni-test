from sqlalchemy import select

from backend.app.clock import utc_now
from backend.app.db import session
from backend.app.enums import FeedbackStatus
from backend.app.models import Feedback


def by_id(feedback_id: int) -> Feedback | None:
    return session().get(Feedback, feedback_id)


def newest_first(user_id: int | None) -> list[Feedback]:
    query = select(Feedback).order_by(Feedback.created_at.desc(), Feedback.id.desc())
    if user_id is not None:
        query = query.where(Feedback.user_id == user_id)
    return list(session().scalars(query))


def has_any() -> bool:
    return session().scalar(select(Feedback.id).limit(1)) is not None


def add(
    user_id: int | None, author_name: str, author_email: str, topic: str, message: str
) -> Feedback:
    entry = Feedback(
        user_id=user_id,
        author_name=author_name,
        author_email=author_email,
        topic=topic,
        message=message,
        status=FeedbackStatus.NEW,
        answer=None,
        created_at=utc_now(),
    )
    session().add(entry)
    session().flush()
    return entry


def answer(entry: Feedback, text: str) -> None:
    entry.answer = text
    entry.status = FeedbackStatus.ANSWERED
    session().flush()
