"""Логи і метрики сервісу.

Кожна подія це один рядок JSON у stdout: так логи можна шукати і рахувати за
полями, а не читати очима. Запити пише middleware, і в кожному рядку є
request_id, той самий, що повертається клієнту в заголовку X-Request-ID.

Метрики живуть у пам'яті процесу, як і події. Після перезапуску лічильники
починаються з нуля, для одного процесу без зовнішнього сховища цього досить.
"""

import json
import logging
import sys
import time
import uuid
from contextvars import ContextVar
from datetime import datetime, timezone
from threading import Lock

from fastapi import Request

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

# Скільки останніх тривалостей тримати для p50 і p95. Більше не треба: процентиль
# по свіжих запитах корисніший, ніж по всіх від старту, і пам'ять не росте.
DURATION_WINDOW = 5000


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        line = {
            "ts": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(
                timespec="milliseconds"
            ),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
            "request_id": request_id_var.get(),
        }
        line.update(getattr(record, "fields", {}))
        return json.dumps(line, ensure_ascii=False)


def build_logger() -> logging.Logger:
    logger = logging.getLogger("app")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger


log = build_logger()


def log_event(level: int, event: str, **fields) -> None:
    """Подія з довільними полями: log_event(logging.INFO, "item_created", item_id=3)."""
    log.log(level, event, extra={"fields": fields})


class Metrics:
    def __init__(self) -> None:
        self._lock = Lock()
        self.requests_total = 0
        self.errors_total = 0
        self.by_status: dict[str, int] = {}
        self.durations: list[float] = []

    def record(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self.requests_total += 1
            if status >= 500:
                self.errors_total += 1
            key = str(status)
            self.by_status[key] = self.by_status.get(key, 0) + 1
            self.durations.append(duration_ms)
            if len(self.durations) > DURATION_WINDOW:
                del self.durations[: len(self.durations) - DURATION_WINDOW]

    @staticmethod
    def _percentile(values: list[float], share: float) -> float:
        if not values:
            return 0.0
        ordered = sorted(values)
        index = min(len(ordered) - 1, int(round(share * (len(ordered) - 1))))
        return round(ordered[index], 2)

    def snapshot(self) -> dict:
        with self._lock:
            durations = list(self.durations)
            return {
                "requests_total": self.requests_total,
                "errors_total": self.errors_total,
                "status_codes": dict(sorted(self.by_status.items())),
                "duration_ms_p50": self._percentile(durations, 0.50),
                "duration_ms_p95": self._percentile(durations, 0.95),
            }


metrics = Metrics()


def level_for(status: int) -> int:
    if status >= 500:
        return logging.ERROR
    if status >= 400:
        return logging.WARNING
    return logging.INFO


async def observe_requests(request: Request, call_next):
    """Middleware: request_id, тривалість, рядок логу і лічильники на кожен запит.

    call_next обгорнутий у try: якщо ендпойнт упав, запит однаково потрапить у
    лог зі статусом 500 і назвою винятку і в errors_total, а виняток летить далі,
    до обробника FastAPI, який і віддасть клієнту 500. Без цього падіння пройшло б
    повз лічильники, і доступність виглядала б стовідсотковою.
    """
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
    token = request_id_var.set(request_id)
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as error:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics.record(500, duration_ms)
        log_request(request, 500, duration_ms, error=type(error).__name__)
        request_id_var.reset(token)
        raise
    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    metrics.record(response.status_code, duration_ms)
    log_request(request, response.status_code, duration_ms)
    response.headers["X-Request-ID"] = request_id
    request_id_var.reset(token)
    return response


def log_request(request: Request, status: int, duration_ms: float, **extra) -> None:
    log_event(
        level_for(status),
        "request",
        method=request.method,
        path=request.url.path,
        status=status,
        duration_ms=duration_ms,
        **extra,
    )
