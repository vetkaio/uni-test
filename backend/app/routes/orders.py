from flask import Blueprint, Response, jsonify

from backend.app import auth, payload, wire
from backend.app.enums import Channel, OrderStatus, PaymentMethod, Role
from backend.app.services import orders

bp = Blueprint("orders", __name__, url_prefix="/api/orders")
MAX_QTY = 999
MAX_ID = 2**31 - 1


def _line(data: dict[str, object]) -> tuple[int, int]:
    return (
        payload.integer(data, "item_id", "Блюдо", 1, MAX_ID),
        payload.integer(data, "qty", "Количество", 1, MAX_QTY),
    )


@bp.get("")
@auth.login_required
def list_orders() -> Response:
    found = orders.for_day(
        payload.query_day("day", "day"), payload.query_choice("status", "status", OrderStatus)
    )
    return jsonify(orders=[wire.order(entry) for entry in found])


@bp.get("/mine")
@auth.login_required
def mine() -> Response:
    found = orders.mine(auth.user())
    return jsonify(orders=[wire.order(entry) for entry in found], limit=orders.MINE_LIMIT)


@bp.post("")
@auth.login_required
def create() -> Response:
    data = payload.body()
    entry = orders.create(
        auth.user(),
        payload.nullable_integer(data, "table_no", "Стол", 1, 999),
        payload.choice(data, "channel", "Где", Channel),
        [_line(line) for line in payload.items_list(data, "lines", "Блюда")],
    )
    return jsonify(order=wire.order(entry))


@bp.get("/<int:order_id>")
@auth.login_required
def get(order_id: int) -> Response:
    return jsonify(order=wire.order(orders.get(order_id)))


@bp.post("/<int:order_id>/lines")
@auth.login_required
def add_line(order_id: int) -> Response:
    item_id, qty = _line(payload.body())
    return jsonify(order=wire.order(orders.add_line(order_id, item_id, qty)))


@bp.delete("/<int:order_id>/lines/<int:line_id>")
@auth.login_required
def remove_line(order_id: int, line_id: int) -> Response:
    return jsonify(order=wire.order(orders.remove_line(order_id, line_id)))


@bp.post("/<int:order_id>/close")
@auth.login_required
def close(order_id: int) -> Response:
    method = payload.choice(payload.body(), "payment_method", "Оплата", PaymentMethod)
    return jsonify(order=wire.order(orders.close(order_id, method)))


@bp.post("/<int:order_id>/cancel")
@auth.roles_required(Role.ADMIN, Role.MANAGER)
def cancel(order_id: int) -> Response:
    return jsonify(order=wire.order(orders.cancel(order_id)))
