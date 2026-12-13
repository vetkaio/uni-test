from datetime import date

from flask import Flask
from flask.testing import FlaskClient

from backend.app import db
from backend.app.repos import daily_sales


def test_summary_sums_and_zero_days(app: Flask, manager: FlaskClient) -> None:
    with app.app_context():
        daily_sales.add_many(
            [
                {"day": date(2024, 1, 1), "item_id": 1, "qty": 3, "revenue_cents": 360},
                {"day": date(2024, 1, 1), "item_id": 2, "qty": 1, "revenue_cents": 130},
                {"day": date(2024, 1, 3), "item_id": 2, "qty": 2, "revenue_cents": 260},
                {"day": date(2024, 1, 9), "item_id": 1, "qty": 9, "revenue_cents": 1080},
            ]
        )
        db.commit()
    report = manager.get("/api/reports/summary?from=2024-01-01&to=2024-01-04").get_json()
    assert report["revenue_cents"] == 750
    assert report["qty"] == 6
    assert [day["revenue_cents"] for day in report["days"]] == [490, 0, 260, 0]
    weekdays = {row["weekday"]: row["revenue_cents"] for row in report["weekdays"]}
    assert weekdays[1] == 490
    assert weekdays[3] == 260
    assert sum(weekdays.values()) == 750
    assert [item["revenue_cents"] for item in report["items"]] == [390, 360]
    assert report["categories"][0]["revenue_cents"] == 750


def test_summary_period_rules(manager: FlaskClient) -> None:
    assert manager.get("/api/reports/summary?from=2024-01-01").status_code == 400
    assert manager.get("/api/reports/summary?from=2024-02-01&to=2024-01-01").status_code == 400
    assert manager.get("/api/reports/summary?from=2020-01-01&to=2024-01-01").status_code == 400
