from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_created_item_is_readable_back():
    storage.clear()

    created = client.post("/items", json={"title": "Перший запис"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    assert client.get("/items").json() != []
    assert client.get(f"/items/{item_id}").json()["title"] == "Перший запис"


def test_patch_changes_only_passed_fields():
    storage.clear()
    created = client.post(
        "/items",
        json={"title": "Концерт", "description": "Зал 1", "status": "new"},
    )
    item_id = created.json()["id"]

    patched = client.patch(f"/items/{item_id}", json={"status": "done"})

    assert patched.status_code == 200
    data = patched.json()
    assert data["title"] == "Концерт"
    assert data["description"] == "Зал 1"
    assert data["status"] == "done"
    assert client.get(f"/items/{item_id}").json() == data


def test_patch_unknown_id_is_404():
    storage.clear()

    response = client.patch("/items/999", json={"title": "Нова назва"})

    assert response.status_code == 404


def test_patch_with_null_is_rejected_and_item_stays():
    storage.clear()
    item_id = client.post("/items", json={"title": "Концерт"}).json()["id"]

    for body in ({"title": None}, {"status": None}, {"description": None}):
        assert client.patch(f"/items/{item_id}", json=body).status_code == 422

    item = client.get(f"/items/{item_id}").json()
    assert item["title"] == "Концерт"
    assert item["status"] == "new"
    assert client.get("/items", params={"q": "кон"}).status_code == 200
