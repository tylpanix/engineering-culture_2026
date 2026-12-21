"""HTTP layer for the event board service."""

import logging
import time
import uuid

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.observability import RequestMetrics, configure_logger
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)
logger = configure_logger(settings.log_level)
metrics = RequestMetrics()

logger.info(
    "service.start",
    extra={"event": "service.start", "app_name": settings.app_name, "app_env": settings.app_env},
)
app.include_router(summary_router)
app.include_router(reports_router)


@app.middleware("http")
async def observe_request(request: Request, call_next) -> Response:
    request_id = uuid.uuid4().hex
    request.state.request_id = request_id
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = (time.perf_counter() - started) * 1000
        logger.error(
            "request",
            extra={
                "event": "request",
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": 500,
                "duration_ms": round(duration_ms, 3),
                "exception": type(exc).__name__,
            },
        )
        metrics.record(500, duration_ms)
        raise

    duration_ms = (time.perf_counter() - started) * 1000
    status = response.status_code
    response.headers["X-Request-ID"] = request_id
    level = logging.INFO if status < 400 else logging.WARNING
    if status >= 500:
        level = logging.ERROR
    logger.log(
        level,
        "request",
        extra={
            "event": "request",
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status": status,
            "duration_ms": round(duration_ms, 3),
        },
    )
    metrics.record(status, duration_ms)
    return response


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    request_id = getattr(request.state, "request_id", "unknown")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"},
        headers={"X-Request-ID": request_id},
    )


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None, sort: str = "created_at", q: str | None = None
) -> list[Item]:
    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    if q:
        query = q.casefold()
        items = [item for item in items if query in item.title.casefold()]
    newest_first = sort.startswith("-")
    field = sort[1:] if newest_first else sort
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate, request: Request) -> Item:
    item = storage.add(payload)
    logger.info(
        "item.created",
        extra={
            "event": "item.created",
            "request_id": request.state.request_id,
            "item_id": item.id,
        },
    )
    return item


@app.get("/metrics")
def get_metrics() -> dict[str, int | float | dict[str, int]]:
    return metrics.snapshot()


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return Response(status_code=204)
