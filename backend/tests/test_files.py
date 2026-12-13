import io
import json
from datetime import date
from pathlib import Path

import pytest
from docx import Document as WordDocument
from flask import Flask
from flask.testing import FlaskClient
from openpyxl import load_workbook

from backend.app import db
from backend.app.repos import daily_sales

GOOD = b"day,code,qty\n2024-01-01,croissant,5\n2024-01-02,baguette,2\n"


def _upload(client: FlaskClient, content: bytes, name: str = "sales.csv") -> object:
    return client.post(
        "/api/uploads",
        data={"file": (io.BytesIO(content), name)},
        content_type="multipart/form-data",
    )


def _seed_sales(app: Flask) -> None:
    with app.app_context():
        daily_sales.add_many(
            [{"day": date(2024, 1, 1), "item_id": 1, "qty": 1, "revenue_cents": 120}]
        )
        db.commit()


def _summary(client: FlaskClient) -> dict:
    return client.get("/api/reports/summary?from=2024-01-01&to=2024-01-02").get_json()


@pytest.mark.parametrize(
    ("method", "path"), [("GET", "/api/documents"), ("POST", "/api/documents")]
)
def test_document_routes_roles(
    anon: FlaskClient, waiter: FlaskClient, manager: FlaskClient, method: str, path: str
) -> None:
    assert anon.open(path, method=method, json={}).status_code == 401
    assert waiter.open(path, method=method, json={}).status_code == 403
    assert manager.open(path, method=method, json={}).status_code in (200, 400)


def test_upload_is_for_admin_only(
    anon: FlaskClient, waiter: FlaskClient, manager: FlaskClient
) -> None:
    assert _upload(anon, GOOD).status_code == 401
    assert _upload(waiter, GOOD).status_code == 403
    assert _upload(manager, GOOD).status_code == 403
    assert manager.get("/api/uploads/1/file").status_code == 403


def test_upload_replaces_sales(app: Flask, admin: FlaskClient) -> None:
    _seed_sales(app)
    response = _upload(admin, GOOD)
    assert response.status_code == 200, response.get_json()
    assert response.get_json()["upload"]["rows"] == 2
    report = _summary(admin)
    assert report["qty"] == 7
    assert report["revenue_cents"] == 5 * 120 + 2 * 130
    listed = admin.get("/api/uploads").get_json()["uploads"]
    file = admin.get(f"/api/uploads/{listed[0]['id']}/file")
    assert file.data == GOOD


def test_bad_file_changes_nothing(app: Flask, admin: FlaskClient) -> None:
    _seed_sales(app)
    bad = GOOD + b"2024-01-03,unknown,1\n"
    response = _upload(admin, bad)
    assert response.status_code == 400
    assert "Строка 4" in response.get_json()["error"]["message"]
    assert _upload(admin, GOOD, "sales.txt").status_code == 400
    assert _summary(admin)["qty"] == 1
    assert admin.get("/api/uploads").get_json()["uploads"] == []


def _sales_document(app: Flask, client: FlaskClient, file_format: str) -> bytes:
    data_dir = Path(app.config["DATA_DIR"])
    data_dir.mkdir(exist_ok=True)
    source = {
        "name": "Набор",
        "url": "https://example.org",
        "license": "CC0",
        "currency": "EUR",
        "period": ["2024-01-01", "2024-01-02"],
    }
    (data_dir / "source.json").write_text(json.dumps(source), encoding="utf-8")
    assert _upload(client, GOOD).status_code == 200
    created = client.post(
        "/api/documents",
        json={
            "kind": "sales_report",
            "format": file_format,
            "from": "2024-01-01",
            "to": "2024-01-02",
        },
    )
    assert created.status_code == 200, created.get_json()
    document_id = created.get_json()["document"]["id"]
    return client.get(f"/api/documents/{document_id}/file").data


def test_sales_report_xlsx_holds_total(app: Flask, admin: FlaskClient) -> None:
    book = load_workbook(io.BytesIO(_sales_document(app, admin, "xlsx")))
    totals = book["Итоги"]
    assert totals["A5"].value == "Выручка, EUR"
    assert float(totals["B5"].value) == 8.6


def test_sales_report_docx_holds_total(app: Flask, admin: FlaskClient) -> None:
    document = WordDocument(io.BytesIO(_sales_document(app, admin, "docx")))
    totals = document.tables[0]
    assert totals.rows[1].cells[0].text == "Выручка, EUR"
    assert totals.rows[1].cells[1].text == "8,60"


def test_sales_report_needs_period(manager: FlaskClient) -> None:
    response = manager.post("/api/documents", json={"kind": "sales_report", "format": "xlsx"})
    assert response.get_json()["error"]["code"] == "period_required"
