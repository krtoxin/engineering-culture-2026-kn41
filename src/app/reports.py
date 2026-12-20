"""Звіти за записами: зведення за статусами і експорт у CSV."""

import csv
import io
import re
from abc import ABC, abstractmethod
from collections import Counter
from pathlib import Path

from fastapi import APIRouter, HTTPException, Response

from app.models import Item
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "status", "created_at")
EXPORT_DIR = "exports"
# Лише ім'я файла з .csv в кінці: без скісних рисок і без "..", тому параметр
# запиту не може вивести запис за теку експорту.
SAFE_FILENAME = re.compile(r"[\w-][\w.-]*\.csv")


def _as_row(item: Item) -> list[str]:
    return [str(item.id), item.title, item.status.value, item.created_at.isoformat()]


def build_csv(items: list[Item]) -> str:
    """Збирає CSV: рядок заголовків і по рядку на запис."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    writer.writerows(_as_row(item) for item in items)
    return buffer.getvalue()


class ReportFormatter(ABC):
    @abstractmethod
    def render(self, items: list[Item]) -> str: ...


class CsvReportFormatter(ReportFormatter):
    def render(self, items: list[Item]) -> str:
        return build_csv(items)


class ReportFormatterFactory:
    _registry: dict[str, type[ReportFormatter]] = {"csv": CsvReportFormatter}

    @classmethod
    def create(cls, name: str = "csv") -> ReportFormatter:
        if name not in cls._registry:
            raise ValueError(f"Невідомий формат звіту: {name}")
        return cls._registry[name]()


@router.get("/summary")
def summary() -> dict[str, int]:
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv(filename: str = "items.csv") -> Response:
    """Віддає CSV і лишає копію у теці експорту."""
    if ".." in filename or not SAFE_FILENAME.fullmatch(filename):
        raise HTTPException(
            status_code=400,
            detail="filename має бути просто ім'ям файла .csv, без шляху",
        )
    content = ReportFormatterFactory.create("csv").render(storage.list_all())
    export_dir = Path(EXPORT_DIR)
    export_dir.mkdir(exist_ok=True)
    (export_dir / filename).write_text(content, encoding="utf-8", newline="")
    return Response(content=content, media_type="text/csv")
