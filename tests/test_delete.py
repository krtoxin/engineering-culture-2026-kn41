import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)
ADMIN = {"X-Admin-Key": "test-admin-key"}


@pytest.fixture(autouse=True)
def admin_key(monkeypatch):
    monkeypatch.setenv("ADMIN_API_KEY", "test-admin-key")


def test_deleted_event_disappears():
    storage.clear()
    item_id = client.post("/items", json={"title": "Скасований концерт"}).json()["id"]

    response = client.delete(f"/items/{item_id}", headers=ADMIN)

    assert response.status_code == 204
    assert client.get("/items").json() == []
    assert client.get(f"/items/{item_id}").status_code == 404


def test_second_delete_gives_404():
    storage.clear()
    item_id = client.post("/items", json={"title": "Подія-дубль"}).json()["id"]

    client.delete(f"/items/{item_id}", headers=ADMIN)

    assert client.delete(f"/items/{item_id}", headers=ADMIN).status_code == 404


def test_delete_keeps_other_events():
    storage.clear()
    first = client.post("/items", json={"title": "Кіновечір"}).json()["id"]
    client.post("/items", json={"title": "Лекція про космос"})

    client.delete(f"/items/{first}", headers=ADMIN)

    titles = [item["title"] for item in client.get("/items").json()]
    assert titles == ["Лекція про космос"]


def test_delete_without_key_keeps_event():
    storage.clear()
    item_id = client.post("/items", json={"title": "Чужа подія"}).json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 401
    assert client.get(f"/items/{item_id}").status_code == 200


def test_delete_with_wrong_key_keeps_event():
    storage.clear()
    item_id = client.post("/items", json={"title": "Чужа подія"}).json()["id"]

    response = client.delete(f"/items/{item_id}", headers={"X-Admin-Key": "guess"})

    assert response.status_code == 401
    assert client.get(f"/items/{item_id}").status_code == 200


def test_delete_is_off_without_env(monkeypatch):
    monkeypatch.delenv("ADMIN_API_KEY", raising=False)
    storage.clear()
    item_id = client.post("/items", json={"title": "Подія"}).json()["id"]

    response = client.delete(f"/items/{item_id}", headers=ADMIN)

    assert response.status_code == 503
    assert client.get(f"/items/{item_id}").status_code == 200
