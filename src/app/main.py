"""HTTP-шар сервісу: ендпойнти афіші, /health і /metrics."""

import logging
import os
import secrets

from fastapi import Depends, FastAPI, Header, HTTPException

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.observability import log_event, metrics, observe_requests
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

app.middleware("http")(observe_requests)
app.include_router(summary_router)
app.include_router(reports_router)

log_event(logging.INFO, "service.start", app_name=settings.app_name, app_env=settings.app_env)


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def read_metrics() -> dict:
    """Лічильники запитів, розбивка за кодами відповіді і p50/p95 тривалості в мс."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(
    q: str = "",
    status: ItemStatus | None = None,
    sort: str = "created_at",
) -> list[Item]:
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    items = storage.list_all()
    if q:
        needle = q.lower()
        items = [item for item in items if needle in item.title.lower()]
    if status is not None:
        items = [item for item in items if item.status == status]
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    log_event(logging.INFO, "item.created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    log_event(logging.INFO, "item.updated", item_id=item.id)
    return item


def require_admin_key(x_admin_key: str = Header(default="")) -> None:
    """Пускає далі лише з ключем адміністратора афіші з оточення.

    Без ADMIN_API_KEY видалення вимкнене (503): краще ніхто не видаляє, ніж
    видаляє будь-хто. Ключ окремий від INTERNAL_API_KEY, бо скрипту розсилки
    видаляти події не треба.
    """
    expected = os.getenv("ADMIN_API_KEY", "").strip()
    if not expected:
        raise HTTPException(status_code=503, detail="ADMIN_API_KEY не задано, видалення вимкнене")
    if not secrets.compare_digest(x_admin_key, expected):
        raise HTTPException(status_code=401, detail="Потрібен ключ адміністратора")


@app.delete("/items/{item_id}", status_code=204, dependencies=[Depends(require_admin_key)])
def delete_item(item_id: int) -> None:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
