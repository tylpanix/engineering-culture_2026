"""Structured request logging and in-process service metrics."""

import json
import logging
import math
import threading
from collections import Counter
from datetime import datetime, timezone
from typing import Any


class JsonFormatter(logging.Formatter):
    """Render one application event as one JSON line."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname.lower(),
            "event": getattr(record, "event", record.getMessage()),
        }
        for field in (
            "request_id",
            "method",
            "path",
            "status",
            "duration_ms",
            "exception",
            "app_name",
            "app_env",
            "item_id",
        ):
            if hasattr(record, field):
                payload[field] = getattr(record, field)
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def configure_logger(level: str) -> logging.Logger:
    logger = logging.getLogger("event_board")
    logger.setLevel(level.upper())
    logger.propagate = False
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    return logger


class RequestMetrics:
    """Thread-safe counters and durations for requests handled by this process."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._status_codes: Counter[int] = Counter()
        self._durations_ms: list[float] = []

    def record(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self._status_codes[status] += 1
            self._durations_ms.append(duration_ms)

    def snapshot(self) -> dict[str, int | float | dict[str, int]]:
        with self._lock:
            status_codes = self._status_codes.copy()
            durations = sorted(self._durations_ms)

        requests_total = sum(status_codes.values())
        errors_total = sum(count for status, count in status_codes.items() if status >= 500)
        p95_index = max(0, math.ceil(len(durations) * 0.95) - 1)
        p95 = round(durations[p95_index], 3) if durations else 0.0
        return {
            "requests_total": requests_total,
            "errors_total": errors_total,
            "status_codes": {str(status): count for status, count in sorted(status_codes.items())},
            "duration_ms_p95": p95,
        }
