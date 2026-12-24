import importlib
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
