from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_ignores_case():
    storage.clear()
    client.post("/items", json={"title": "Кіновечір у гуртожитку"})
    client.post("/items", json={"title": "Вечір настільних ігор"})
    client.post("/items", json={"title": "НІЧ КІНО"})

    titles = [item["title"] for item in client.get("/items", params={"q": "кіно"}).json()]

    assert titles == ["Кіновечір у гуртожитку", "НІЧ КІНО"]


def test_no_matches_gives_empty_list():
    storage.clear()
    client.post("/items", json={"title": "Лекція про космос"})

    response = client.get("/items", params={"q": "кіно"})

    assert response.status_code == 200
    assert response.json() == []


def test_empty_query_returns_full_list():
    storage.clear()
    client.post("/items", json={"title": "Кіновечір"})
    client.post("/items", json={"title": "Лекція про космос"})

    response = client.get("/items", params={"q": ""})

    assert response.status_code == 200
    assert len(response.json()) == 2
