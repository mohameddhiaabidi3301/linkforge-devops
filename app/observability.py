"""LinkForge observability: Prometheus metrics and structured JSON logs."""

import json
import logging
import os
import sys
import time
from collections.abc import Awaitable, Callable
from datetime import datetime, timezone

from fastapi import FastAPI, Request, Response
from opentelemetry import trace
from prometheus_client import Counter, Gauge, Histogram

EXCLUDED_PATHS = frozenset({"/health", "/ready", "/metrics"})
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

REQUEST_COUNT = Counter(
    "http_requests_total", "Total HTTP requests", ["method", "path", "status"]
)
REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)
REQUESTS_IN_PROGRESS = Gauge("http_requests_in_progress", "In-flight HTTP requests")
LINKS_CREATED = Counter("links_created_total", "Total shortened links created")
REDIRECTS_TOTAL = Counter("redirects_total", "Total successful redirects")


class _JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
        }
        fields = getattr(record, "fields", None)
        if isinstance(fields, dict):
            payload.update(fields)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def _configure_logger() -> logging.Logger:
    logger = logging.getLogger("linkforge")
    logger.setLevel(LOG_LEVEL)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(_JsonFormatter())
        logger.addHandler(handler)
    logger.propagate = False
    return logger


def _route_template(request: Request) -> str:
    route = request.scope.get("route")
    return route.path if route is not None else "unmatched"


def _trace_fields() -> dict[str, str]:
    ctx = trace.get_current_span().get_span_context()
    if ctx.is_valid:
        return {"trace_id": f"{ctx.trace_id:032x}", "span_id": f"{ctx.span_id:016x}"}
    return {}


logger = _configure_logger()


def setup_observability(app: FastAPI) -> None:
    """Attach HTTP metrics and structured JSON request logging middleware."""

    @app.middleware("http")
    async def observe_request(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        start = time.perf_counter()
        REQUESTS_IN_PROGRESS.inc()
        status = 500
        failed = False
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        except Exception:
            failed = True
            raise
        finally:
            REQUESTS_IN_PROGRESS.dec()
            elapsed = time.perf_counter() - start
            route = _route_template(request)
            REQUEST_COUNT.labels(request.method, route, str(status)).inc()
            REQUEST_DURATION.labels(request.method, route).observe(elapsed)
            if request.url.path not in EXCLUDED_PATHS:
                level = logging.ERROR if status >= 500 else (logging.WARNING if status >= 400 else logging.INFO)
                fields: dict[str, object] = {
                    "method": request.method,
                    "route": route,
                    "path": request.url.path,
                    "status": status,
                    "duration_ms": round(elapsed * 1000, 2),
                    "client_ip": request.client.host if request.client else "",
                    **_trace_fields(),
                }
                logger.log(level, "http_request", extra={"fields": fields}, exc_info=failed)
