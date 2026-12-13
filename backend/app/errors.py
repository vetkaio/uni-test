from flask import Flask, Response, current_app, jsonify
from werkzeug.exceptions import HTTPException

HTTP_REFUSALS: dict[int, tuple[str, str]] = {
    400: ("bad_request", "Сервер не понял запрос. Обновите страницу и повторите действие."),
    404: ("not_found", "Такого адреса нет. Проверьте ссылку или вернитесь на главную."),
    405: ("method_not_allowed", "Этот адрес не принимает такой запрос. Обновите страницу."),
    413: ("too_large", "Файл или запрос больше 5 МБ. Уменьшите его и повторите."),
}
SERVER_FAILURE = (
    "internal",
    "На сервере произошла ошибка. Повторите действие через минуту; "
    "если ошибка повторится, сообщите администратору.",
)


class AppError(Exception):
    def __init__(self, code: str, message: str, status: int) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def not_found(message: str) -> AppError:
    return AppError("not_found", message, 404)


def _refusal(code: str, message: str, status: int) -> tuple[Response, int]:
    return jsonify(error={"code": code, "message": message}), status


def _app_error(error: AppError) -> tuple[Response, int]:
    return _refusal(error.code, error.message, error.status)


def _http_error(error: HTTPException) -> tuple[Response, int]:
    status = error.code if error.code is not None else 500
    if status >= 500:
        return _refusal(*SERVER_FAILURE, status)
    code, message = HTTP_REFUSALS.get(status, HTTP_REFUSALS[400])
    return _refusal(code, message, status)


def _unexpected(error: Exception) -> tuple[Response, int]:
    current_app.logger.exception("Необработанная ошибка запроса", exc_info=error)
    return _refusal(*SERVER_FAILURE, 500)


def init_app(app: Flask) -> None:
    app.register_error_handler(AppError, _app_error)
    app.register_error_handler(HTTPException, _http_error)
    app.register_error_handler(Exception, _unexpected)
