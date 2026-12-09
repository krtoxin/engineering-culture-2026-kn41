from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_deleted_event_disappears():
    storage.clear()
    item_id = client.post("/items", json={"title": "Скасований концерт"}).json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert client.get("/items").json() == []
    assert client.get(f"/items/{item_id}").status_code == 404


def test_second_delete_gives_404():
    storage.clear()
    item_id = client.post("/items", json={"title": "Подія-дубль"}).json()["id"]

    client.delete(f"/items/{item_id}")

    assert client.delete(f"/items/{item_id}").status_code == 404


def test_delete_keeps_other_events():
    storage.clear()
    first = client.post("/items", json={"title": "Кіновечір"}).json()["id"]
    client.post("/items", json={"title": "Лекція про космос"})

    client.delete(f"/items/{first}")

    titles = [item["title"] for item in client.get("/items").json()]
    assert titles == ["Лекція про космос"]
