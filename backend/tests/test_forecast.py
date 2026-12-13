import json
from datetime import date
from pathlib import Path

from flask import Flask
from flask.testing import FlaskClient

from backend.app import db
from backend.app.repos import daily_sales


def _write_artifacts(folder: Path) -> None:
    (folder / "plots").mkdir(parents=True)
    (folder / "plots" / "history.png").write_bytes(b"\x89PNG")
    (folder / "metrics.json").write_text(
        json.dumps({"accuracy_percent": 80.5, "scores": []}),
        encoding="utf-8",
    )
    (folder / "forecast.csv").write_text(
        "day,code,qty\n2024-01-11,croissant,4.5\n2024-01-12,croissant,5\n2024-01-11,baguette,7\n",
        encoding="utf-8",
    )
    (folder / "backtest.csv").write_text(
        "day,code,actual,gru,naive_week,moving_average\n2024-01-05,croissant,3,2.5,4,3.2\n",
        encoding="utf-8",
    )


def test_model_missing_without_artifacts(anon: FlaskClient) -> None:
    for path in ("/api/forecast/overview", "/api/forecast?item_id=1", "/api/metrics"):
        response = anon.get(path)
        assert response.status_code == 404
        assert response.get_json()["error"]["code"] == "model_missing"


def test_forecast_shape_from_files(app: Flask, anon: FlaskClient, waiter: FlaskClient) -> None:
    _write_artifacts(Path(app.config["ARTIFACTS_DIR"]))
    with app.app_context():
        daily_sales.add_many(
            [
                {"day": date(2024, 1, 10), "item_id": 1, "qty": 6, "revenue_cents": 720},
                {"day": date(2024, 1, 4), "item_id": 1, "qty": 2, "revenue_cents": 240},
                {"day": date(2024, 1, 3), "item_id": 1, "qty": 50, "revenue_cents": 6000},
            ]
        )
        db.commit()
    overview = anon.get("/api/forecast/overview").get_json()
    assert overview["from"] == "2024-01-11"
    assert overview["to"] == "2024-01-12"
    croissant = next(item for item in overview["items"] if item["item_id"] == 1)
    assert croissant["forecast_qty"] == 9.5
    assert croissant["last_week_qty"] == 8
    detail = anon.get("/api/forecast?item_id=1").get_json()
    assert len(detail["history"]) == 56
    assert detail["history"][-1] == {"day": "2024-01-10", "qty": 6}
    assert detail["forecast"] == [
        {"day": "2024-01-11", "qty": 4.5},
        {"day": "2024-01-12", "qty": 5},
    ]
    assert detail["backtest"][0]["gru"] == 2.5
    metrics = anon.get("/api/metrics").get_json()
    assert metrics["plots"] == ["/api/plots/history.png"]
    assert metrics["accuracy_percent"] == 80.5
    assert anon.get("/api/plots/history.png").status_code == 200
    assert anon.get("/api/plots/..%2Fmetrics.json").status_code == 404
    upcoming = waiter.get("/api/dashboard").get_json()["forecast_next"]
    assert upcoming["day"] == "2024-01-11"
    assert [item["item_id"] for item in upcoming["items"]] == [2, 1]
