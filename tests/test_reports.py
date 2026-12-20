"""Звіти: експорт має працювати на справжніх записах і не писати файл куди завгодно."""

import csv
import io

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models import ItemStatus
from app.reports import build_csv
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_storage_and_cwd(tmp_path, monkeypatch):
    # Експорт пише копію у теку exports відносно робочого каталогу,
    # тому кожен тест працює у своєму тимчасовому каталозі.
    monkeypatch.chdir(tmp_path)
    storage.clear()


def test_summary_counts_statuses():
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_build_csv_has_row_for_every_item():
    client.post("/items", json={"title": "Лекція, з комою"})
    client.post("/items", json={"title": 'Концерт "Осінь"', "status": "done"})

    rows = list(csv.reader(io.StringIO(build_csv(storage.list_all()))))

    assert rows[0] == ["id", "title", "status", "created_at"]
    assert [row[1:3] for row in rows[1:]] == [
        ["Лекція, з комою", ItemStatus.new.value],
        ['Концерт "Осінь"', ItemStatus.done.value],
    ]


def test_export_returns_created_item():
    client.post("/items", json={"title": "Заявка, з комою"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    rows = list(csv.reader(io.StringIO(response.text)))
    assert len(rows) == 2
    assert rows[1][1] == "Заявка, з комою"


def test_export_keeps_copy_in_export_dir(tmp_path):
    client.post("/items", json={"title": "Виставка"})

    response = client.get("/reports/export.csv", params={"filename": "december.csv"})

    saved = tmp_path / "exports" / "december.csv"
    assert response.status_code == 200
    assert saved.read_bytes().decode("utf-8") == response.text


@pytest.mark.parametrize("name", ["../escape.csv", "{tmp}/escape.csv", "nested/escape.csv"])
def test_export_does_not_write_outside_export_dir(tmp_path, name):
    filename = name.format(tmp=tmp_path)

    response = client.get("/reports/export.csv", params={"filename": filename})

    assert response.status_code == 400
    assert not (tmp_path / "escape.csv").exists()
    assert not (tmp_path / "exports" / "nested").exists()
