from backend.app.errors import not_found
from backend.app.models import Feedback, User
from backend.app.repos import feedback
from backend.app.services.accounts import normalized_email


def send_as_user(author: User, topic: str, message: str) -> Feedback:
    return feedback.add(author.id, author.name, author.email, topic, message)


def send_as_guest(name: str, email: str, topic: str, message: str) -> Feedback:
    return feedback.add(None, name, normalized_email(email), topic, message)


def mine(author: User) -> list[Feedback]:
    return feedback.newest_first(author.id)


def everything() -> list[Feedback]:
    return feedback.newest_first(None)


def answer(feedback_id: int, text: str) -> Feedback:
    entry = feedback.by_id(feedback_id)
    if entry is None:
        raise not_found("Обращение не найдено. Обновите список обращений.")
    feedback.answer(entry, text)
    return entry
