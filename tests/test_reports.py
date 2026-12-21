from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_created_item(tmp_path, monkeypatch):
    storage.clear()
    monkeypatch.chdir(tmp_path)
    created = client.post("/items", json={"title": "Концерт подій"})

    response = client.get("/reports/export.csv")

    assert created.status_code == 201
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "Концерт подій" in response.text
    assert (tmp_path / "exports" / "items.csv").is_file()


def test_export_does_not_accept_path_from_query(tmp_path, monkeypatch):
    storage.clear()
    monkeypatch.chdir(tmp_path)
    client.post("/items", json={"title": "Вистава"})

    response = client.get("/reports/export.csv?filename=../../escaped.csv")

    assert response.status_code == 200
    assert "Вистава" in response.text
    assert not (tmp_path / "escaped.csv").exists()
    assert (tmp_path / "exports" / "items.csv").is_file()
