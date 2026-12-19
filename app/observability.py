"""LinkForge observability: Prometheus metrics, JSON logs, and OpenTelemetry tracing."""

import json
import logging
import os
import sys
import time
from collections.abc import Awaitable, Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_client import Counter, Gauge, Histogram

EXCLUDED_PATHS = frozenset({"/health", "/ready", "/metrics"})
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Permissions-Policy": "geolocation=(), microphone=(), camera=(), interest-cohort=(), payment=(), usb=()",
    "Cache-Control": "no-store",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
}

REQUEST_COUNT = Counter("http_requests_total", "Total HTTP requests", ["method", "path", "status"])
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
            "timestamp": datetime.now(UTC).isoformat(),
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
    log = logging.getLogger("linkforge")
    log.setLevel(LOG_LEVEL)
    if not log.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(_JsonFormatter())
        log.addHandler(handler)
    log.propagate = False
    return log


def _configure_tracing(app: FastAPI) -> None:
    if os.getenv("OTEL_SDK_DISABLED", "false").lower() == "true":
        return
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://jaeger:4318").rstrip("/")
    if not endpoint.endswith("/v1/traces"):
        endpoint = f"{endpoint}/v1/traces"
    provider = TracerProvider(resource=Resource.create({"service.name": "linkforge"}))
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint)))
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(app, tracer_provider=provider, excluded_urls="health,ready,metrics")


def _trace_fields() -> dict[str, str]:
    ctx = trace.get_current_span().get_span_context()
    if ctx.is_valid:
        return {"trace_id": f"{ctx.trace_id:032x}", "span_id": f"{ctx.span_id:016x}"}
    return {}


@contextmanager
def redis_span(operation: str) -> Iterator[None]:
    """Wrap a Redis operation in a custom child span."""
    tracer = trace.get_tracer("linkforge")
    with tracer.start_as_current_span(f"redis.{operation}", attributes={"db.system": "redis"}):
        yield


def _route_template(request: Request) -> str:
    route = request.scope.get("route")
    return route.path if route is not None else "unmatched"


logger = _configure_logger()


def setup_observability(app: FastAPI) -> None:
    """Attach HTTP metrics, structured JSON logs, and OpenTelemetry tracing."""

    @app.middleware("http")
    async def observe_request(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        start = time.perf_counter()
        REQUESTS_IN_PROGRESS.inc()
        status = 500
        exc: Exception | None = None
        try:
            response = await call_next(request)
            status = response.status_code
        except Exception as err:
            exc = err
            response = JSONResponse(status_code=500, content={"detail": "Internal Server Error"})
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
                logger.log(level, "http_request", extra={"fields": fields}, exc_info=exc)
        # Use setdefault so a route-level header can override a default without being overwritten.
        for key, value in SECURITY_HEADERS.items():
            response.headers.setdefault(key, value)
        return response

    _configure_tracing(app)
