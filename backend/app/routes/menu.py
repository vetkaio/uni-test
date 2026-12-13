from flask import Blueprint, Response, jsonify

from backend.app import auth, payload, wire
from backend.app.enums import Role
from backend.app.services import menu

bp = Blueprint("menu", __name__, url_prefix="/api/menu")
EDITORS = (Role.ADMIN, Role.MANAGER)
MAX_PRICE = 10_000_000


@bp.get("")
def full_menu() -> Response:
    groups = menu.menu(auth.optional_user())
    return jsonify(categories=[wire.category(group, dishes) for group, dishes in groups])


@bp.post("/categories")
@auth.roles_required(*EDITORS)
def create_category() -> Response:
    group = menu.create_category(payload.text(payload.body(), "name", "Название", 80))
    return jsonify(category=wire.category(group, []))


@bp.patch("/categories/<int:category_id>")
@auth.roles_required(*EDITORS)
def rename_category(category_id: int) -> Response:
    name = payload.text(payload.body(), "name", "Название", 80)
    group = menu.rename_category(category_id, name)
    return jsonify(category=wire.category(group, menu.items_of(group)))


@bp.post("/items")
@auth.roles_required(*EDITORS)
def create_item() -> Response:
    data = payload.body()
    dish = menu.create_item(
        payload.integer(data, "category_id", "Категория", 1, 2**31 - 1),
        payload.text(data, "name", "Название", 120),
        payload.integer(data, "price_cents", "Цена", 0, MAX_PRICE),
    )
    return jsonify(item=wire.item(dish))


@bp.get("/items/<int:item_id>")
def get_item(item_id: int) -> Response:
    return jsonify(item=wire.item(menu.item(item_id)))


@bp.patch("/items/<int:item_id>")
@auth.roles_required(*EDITORS)
def update_item(item_id: int) -> Response:
    data = payload.body()
    dish = menu.update_item(
        item_id,
        payload.text(data, "name", "Название", 120) if "name" in data else None,
        payload.integer(data, "price_cents", "Цена", 0, MAX_PRICE)
        if "price_cents" in data
        else None,
        payload.integer(data, "category_id", "Категория", 1, 2**31 - 1)
        if "category_id" in data
        else None,
        payload.flag(data, "is_active", "Продаётся") if "is_active" in data else None,
    )
    return jsonify(item=wire.item(dish))
