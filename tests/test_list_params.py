from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_unknown_status_is_rejected():
    storage.clear()

    response = client.get("/items", params={"status": "soon"})

    assert response.status_code == 422
    assert "new" in response.text


def test_sort_works_together_with_filter():
    storage.clear()
    client.post("/items", json={"title": "Старий анонс"})
    client.post("/items", json={"title": "Минула лекція", "status": "done"})
    client.post("/items", json={"title": "Новий анонс"})

    response = client.get("/items", params={"status": "new", "sort": "-created_at"})

    titles = [item["title"] for item in response.json()]
    assert titles == ["Новий анонс", "Старий анонс"]
