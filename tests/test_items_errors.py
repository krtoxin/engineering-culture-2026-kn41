from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_missing_event_gives_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_event_with_empty_title_is_rejected():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_event_with_unknown_status_is_rejected():
    storage.clear()

    response = client.post("/items", json={"title": "Кіновечір", "status": "soon"})

    assert response.status_code == 422
    assert client.get("/items").json() == []
