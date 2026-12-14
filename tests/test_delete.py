from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_delete_item_returns_204_and_removes_it_from_list():
    storage.clear()
    created = client.post("/items", json={"title": "Вигадана подія"})
    item_id = created.json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert response.content == b""
    remaining_ids = {item["id"] for item in client.get("/items").json()}
    assert item_id not in remaining_ids


def test_repeating_delete_returns_404():
    storage.clear()
    created = client.post("/items", json={"title": "Вигадана подія"})
    item_id = created.json()["id"]
    assert client.delete(f"/items/{item_id}").status_code == 204

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 404
