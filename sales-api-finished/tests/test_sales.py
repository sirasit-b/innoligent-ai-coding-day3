import importlib
import sqlite3
from datetime import datetime, timedelta, timezone
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    import app.main as main
    importlib.reload(main)
    return TestClient(main.app)


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_and_list_sale(client):
    r = client.post("/sales", json={"product": "Sensor A", "qty": 2, "price": 1500})
    assert r.status_code == 201
    assert r.json()["id"] == 1
    rows = client.get("/sales").json()
    assert len(rows) == 1 and rows[0]["product"] == "Sensor A"


def test_get_sale_not_found(client):
    assert client.get("/sales/99").status_code == 404


def thai_today():
    return (datetime.now(timezone.utc) + timedelta(hours=7)).date().isoformat()


def test_daily_report_empty(client):
    r = client.get("/reports/daily", params={"start": "2026-12-01", "end": "2026-12-31"})
    assert r.status_code == 200
    assert r.json() == []


def test_daily_report_today(client):
    client.post("/sales", json={"product": "Sensor A", "qty": 2, "price": 1500})
    client.post("/sales", json={"product": "Sensor B", "qty": 3, "price": 250.5})
    today = thai_today()
    r = client.get("/reports/daily", params={"start": today, "end": today})
    assert r.status_code == 200
    assert r.json() == [{"date": today, "orders": 2, "items": 5, "revenue": 3751.5}]


def add_sale(tmp_path, product, qty, price, created_at):
    """Insert a sale with a fixed created_at (UTC). Call after the client fixture
    has created the table in tmp_path / "test.db"."""
    with sqlite3.connect(tmp_path / "test.db") as c:
        c.execute("INSERT INTO sales(product, qty, price, created_at) VALUES (?,?,?,?)",
                  (product, qty, price, created_at))


def test_daily_report_multiple_days(client, tmp_path):
    add_sale(tmp_path, "A", 1, 100, "2026-12-03 03:00:00")
    add_sale(tmp_path, "B", 2, 50, "2026-12-01 03:00:00")
    add_sale(tmp_path, "C", 4, 25.25, "2026-12-01 05:00:00")
    r = client.get("/reports/daily", params={"start": "2026-12-01", "end": "2026-12-03"})
    assert r.status_code == 200
    assert r.json() == [
        {"date": "2026-12-01", "orders": 2, "items": 6, "revenue": 201.0},
        {"date": "2026-12-03", "orders": 1, "items": 1, "revenue": 100.0},
    ]


def test_daily_report_uses_thai_time(client, tmp_path):
    add_sale(tmp_path, "A", 1, 100, "2026-12-01 16:59:59")  # 23:59:59 Thai, Dec 1
    add_sale(tmp_path, "B", 1, 200, "2026-12-01 17:30:00")  # 00:30 Thai, Dec 2
    r = client.get("/reports/daily", params={"start": "2026-12-01", "end": "2026-12-02"})
    assert r.json() == [
        {"date": "2026-12-01", "orders": 1, "items": 1, "revenue": 100.0},
        {"date": "2026-12-02", "orders": 1, "items": 1, "revenue": 200.0},
    ]


def test_daily_report_range_is_inclusive(client, tmp_path):
    add_sale(tmp_path, "before", 1, 1, "2026-11-30 03:00:00")
    add_sale(tmp_path, "first", 1, 10, "2026-12-01 03:00:00")
    add_sale(tmp_path, "last", 1, 20, "2026-12-05 03:00:00")
    add_sale(tmp_path, "after", 1, 1, "2026-12-06 03:00:00")
    rows = client.get("/reports/daily", params={"start": "2026-12-01", "end": "2026-12-05"}).json()
    assert [r["date"] for r in rows] == ["2026-12-01", "2026-12-05"]
    assert sum(r["revenue"] for r in rows) == 30.0


def test_daily_report_start_after_end(client):
    r = client.get("/reports/daily", params={"start": "2026-12-05", "end": "2026-12-01"})
    assert r.status_code == 400


@pytest.mark.parametrize("params", [
    {"start": "2026-13-01", "end": "2026-12-31"},
    {"start": "01/12/2026", "end": "2026-12-31"},
    {"start": "2026-12-01"},
    {},
])
def test_daily_report_bad_params(client, params):
    assert client.get("/reports/daily", params=params).status_code == 422


def test_openapi_every_endpoint_documented(client):
    spec = client.get("/openapi.json").json()
    for path, ops in spec["paths"].items():
        for method, op in ops.items():
            name = f"{method.upper()} {path}"
            assert op.get("tags"), f"{name} has no tags"
            assert op.get("summary"), f"{name} has no summary"
            assert op.get("description"), f"{name} has no description"
            ok = next(v for k, v in op["responses"].items() if k.startswith("2"))
            assert "$ref" in str(ok["content"]["application/json"]["schema"]), \
                f"{name} has no response schema"


def test_openapi_json_is_up_to_date(client):
    """openapi.json must match the app. If this fails, run
    python scripts/export_openapi.py"""
    from pathlib import Path
    from scripts.export_openapi import render
    import app.main as main
    saved = Path(__file__).resolve().parent.parent / "openapi.json"
    assert saved.read_text(encoding="utf-8") == render(main.app)
