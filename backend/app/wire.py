from backend.app.clock import iso
from backend.app.models import (
    Category,
    Document,
    Feedback,
    MenuItem,
    Order,
    TrainingRun,
    Upload,
    User,
)


def user(account: User) -> dict[str, object]:
    return {
        "id": account.id,
        "email": account.email,
        "name": account.name,
        "role": account.role.value,
        "is_active": account.is_active,
        "created_at": iso(account.created_at),
    }


def item(dish: MenuItem) -> dict[str, object]:
    return {
        "id": dish.id,
        "code": dish.code,
        "category_id": dish.category_id,
        "name": dish.name,
        "price_cents": dish.price_cents,
        "is_active": dish.is_active,
    }


def category(group: Category, dishes: list[MenuItem]) -> dict[str, object]:
    return {
        "id": group.id,
        "name": group.name,
        "position": group.position,
        "items": [item(dish) for dish in dishes],
    }


def order(entry: Order) -> dict[str, object]:
    lines = [
        {
            "id": line.id,
            "item_id": line.item_id,
            "name": line.name,
            "qty": line.qty,
            "unit_price_cents": line.unit_price_cents,
            "amount_cents": line.qty * line.unit_price_cents,
        }
        for line in entry.lines
    ]
    return {
        "id": entry.id,
        "table_no": entry.table_no,
        "channel": entry.channel.value,
        "status": entry.status.value,
        "waiter": _person(entry.waiter),
        "opened_at": iso(entry.opened_at),
        "closed_at": iso(entry.closed_at) if entry.closed_at is not None else None,
        "payment_method": entry.payment_method.value if entry.payment_method else None,
        "total_cents": sum(line.qty * line.unit_price_cents for line in entry.lines),
        "lines": lines,
    }


def feedback(entry: Feedback) -> dict[str, object]:
    return {
        "id": entry.id,
        "author": {"name": entry.author_name, "email": entry.author_email},
        "topic": entry.topic,
        "message": entry.message,
        "status": entry.status.value,
        "answer": entry.answer,
        "created_at": iso(entry.created_at),
    }


def _person(account: User) -> dict[str, object]:
    return {"id": account.id, "name": account.name}


def upload(entry: Upload) -> dict[str, object]:
    return {
        "id": entry.id,
        "filename": entry.filename,
        "size_bytes": entry.size_bytes,
        "rows": entry.rows,
        "uploaded_by": _person(entry.uploader),
        "created_at": iso(entry.created_at),
    }


def document(entry: Document) -> dict[str, object]:
    return {
        "id": entry.id,
        "kind": entry.kind.value,
        "format": entry.format.value,
        "title": entry.title,
        "size_bytes": entry.size_bytes,
        "created_by": _person(entry.creator),
        "created_at": iso(entry.created_at),
    }


def training_run(entry: TrainingRun) -> dict[str, object]:
    return {
        "id": entry.id,
        "status": entry.status.value,
        "started_by": _person(entry.starter),
        "started_at": iso(entry.started_at),
        "finished_at": iso(entry.finished_at) if entry.finished_at is not None else None,
        "message": entry.message,
    }
