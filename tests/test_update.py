import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_patch_updates_only_fields_in_request():
    storage.clear()
    created = client.post(
        "/items",
        json={"title": "Чернетка", "description": "Опис події", "status": "new"},
    )
    item_id = created.json()["id"]

    response = client.patch(f"/items/{item_id}", json={"title": "Анонс"})

    assert response.status_code == 200
    assert response.json()["title"] == "Анонс"
    assert response.json()["description"] == "Опис події"
    assert response.json()["status"] == "new"


@pytest.mark.parametrize("status", ["new", "in_progress", "done"])
def test_patch_accepts_each_event_status(status):
    storage.clear()
    created = client.post("/items", json={"title": "Вигадана подія"})
    item_id = created.json()["id"]

    response = client.patch(f"/items/{item_id}", json={"status": status})

    assert response.status_code == 200
    assert response.json()["status"] == status


def test_patch_unknown_item_returns_404():
    storage.clear()

    response = client.patch("/items/999", json={"title": "Оновлена назва"})

    assert response.status_code == 404


def test_patch_rejects_unknown_status():
    storage.clear()
    created = client.post("/items", json={"title": "Вигадана подія"})
    item_id = created.json()["id"]

    response = client.patch(f"/items/{item_id}", json={"status": "scheduled"})

    assert response.status_code == 422
