from pathlib import Path

from flask import current_app

from backend.app.repos import tables


def status() -> dict[str, object]:
    root = Path(current_app.config["PROJECT_ROOT"])
    return {
        "database": tables.backend_name(),
        "tables": [{"name": name, "rows": rows} for name, rows in tables.row_counts()],
        "models": [
            {"file": path.name, "size_bytes": path.stat().st_size}
            for path in sorted(root.glob("model*.pt"))
        ],
    }
