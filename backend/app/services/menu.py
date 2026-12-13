import secrets

from backend.app.enums import Role
from backend.app.errors import AppError, not_found
from backend.app.models import Category, MenuItem, User
from backend.app.repos import categories, menu_items

EDITORS = (Role.ADMIN, Role.MANAGER)


def menu(viewer: User | None) -> list[tuple[Category, list[MenuItem]]]:
    editor = viewer is not None and viewer.role in EDITORS
    dishes = menu_items.all_items(include_inactive=editor)
    grouped: dict[int, list[MenuItem]] = {}
    for dish in dishes:
        grouped.setdefault(dish.category_id, []).append(dish)
    return [(group, grouped.get(group.id, [])) for group in categories.ordered()]


def _category(category_id: int) -> Category:
    group = categories.by_id(category_id)
    if group is None:
        raise not_found("Категория не найдена. Обновите меню и выберите категорию снова.")
    return group


def _unique_name(name: str, own_id: int | None) -> None:
    existing = categories.by_name(name)
    if existing is not None and existing.id != own_id:
        raise AppError(
            "category_exists", "Категория с таким названием уже есть. Выберите другое.", 409
        )


def create_category(name: str) -> Category:
    _unique_name(name, None)
    return categories.add(name)


def rename_category(category_id: int, name: str) -> Category:
    group = _category(category_id)
    _unique_name(name, group.id)
    categories.rename(group, name)
    return group


def items_of(group: Category) -> list[MenuItem]:
    return menu_items.in_category(group.id)


def item(item_id: int) -> MenuItem:
    dish = menu_items.by_id(item_id)
    if dish is None:
        raise not_found("Блюдо не найдено. Обновите меню.")
    return dish


def create_item(category_id: int, name: str, price_cents: int) -> MenuItem:
    group = _category(category_id)
    return menu_items.add(f"item-{secrets.token_hex(4)}", group.id, name, price_cents)


def update_item(
    item_id: int,
    name: str | None,
    price_cents: int | None,
    category_id: int | None,
    is_active: bool | None,
) -> MenuItem:
    dish = item(item_id)
    if category_id is not None:
        _category(category_id)
    menu_items.update(dish, name, price_cents, category_id, is_active)
    return dish
