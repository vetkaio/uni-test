from flask import Blueprint, Response, jsonify

from backend.app import auth, payload, wire
from backend.app.enums import Role
from backend.app.services import feedback

bp = Blueprint("feedback", __name__, url_prefix="/api/feedback")
READERS = (Role.ADMIN, Role.MANAGER)


@bp.post("")
def send() -> Response:
    data = payload.body()
    topic = payload.text(data, "topic", "Тема", 200)
    message = payload.text(data, "message", "Сообщение", 4000)
    author = auth.optional_user()
    if author is None:
        entry = feedback.send_as_guest(
            payload.text(data, "name", "Имя", 100),
            payload.text(data, "email", "Почта", 254),
            topic,
            message,
        )
    else:
        entry = feedback.send_as_user(author, topic, message)
    return jsonify(feedback=wire.feedback(entry))


@bp.get("/mine")
@auth.login_required
def mine() -> Response:
    return jsonify(feedback=[wire.feedback(entry) for entry in feedback.mine(auth.user())])


@bp.get("")
@auth.roles_required(*READERS)
def everything() -> Response:
    return jsonify(feedback=[wire.feedback(entry) for entry in feedback.everything()])


@bp.post("/<int:feedback_id>/answer")
@auth.roles_required(*READERS)
def answer(feedback_id: int) -> Response:
    text = payload.text(payload.body(), "answer", "Ответ", 4000)
    return jsonify(feedback=wire.feedback(feedback.answer(feedback_id, text)))
