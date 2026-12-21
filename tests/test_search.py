from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_matches_title_without_case():
    storage.clear()
    client.post("/items", json={"title": "Open Air концерт"})

    response = client.get("/items?q=air%20КОН")

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Open Air концерт"]


def test_search_combines_with_status_filter():
    storage.clear()
    client.post("/items", json={"title": "Board meeting", "status": "new"})
    client.post("/items", json={"title": "Board meeting archive", "status": "done"})

    response = client.get("/items?status=done&q=board")

    assert [item["title"] for item in response.json()] == ["Board meeting archive"]


def test_empty_search_returns_unfiltered_list():
    storage.clear()
    client.post("/items", json={"title": "Community event"})

    all_items = client.get("/items").json()
    empty_search = client.get("/items?q=").json()

    assert empty_search == all_items
