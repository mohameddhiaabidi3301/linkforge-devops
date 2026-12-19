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
        ts = datetime.now(UTC).isoformat()
        payload = {"timestamp": ts, "level": record.levelname, "message": record.getMessage()}
        if isinstance(fields := getattr(record, "fields", None), dict):
            payload.update(fields)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


logger = logging.getLogger("linkforge")
logger.setLevel(os.getenv("LOG_LEVEL", "INFO").upper())
if not logger.handlers:
    _h = logging.StreamHandler(sys.stdout)
    _h.setFormatter(_JsonFormatter())
    logger.addHandler(_h)
logger.propagate = False


def _configure_tracing(app: FastAPI) -> None:
    if os.getenv("OTEL_SDK_DISABLED", "false").lower() == "true":
        return
    ep = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://jaeger:4318").rstrip("/")
    provider = TracerProvider(resource=Resource.create({"service.name": "linkforge"}))
    provider.add_span_processor(
        BatchSpanProcessor(OTLPSpanExporter(endpoint=ep if ep.endswith("/v1/traces") else f"{ep}/v1/traces"))
    )
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(app, tracer_provider=provider, excluded_urls="health,ready,metrics")


@contextmanager
def redis_span(operation: str) -> Iterator[None]:
    """Wrap a Redis operation in a custom child span."""
    with trace.get_tracer("linkforge").start_as_current_span(f"redis.{operation}", attributes={"db.system": "redis"}):
        yield


def setup_observability(app: FastAPI) -> None:
    """Attach HTTP metrics, structured JSON logs, security headers, and OpenTelemetry tracing."""

    @app.middleware("http")
    async def observe_request(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        start, status, exc = time.perf_counter(), 500, None
        REQUESTS_IN_PROGRESS.inc()
        try:
            response = await call_next(request)
            status = response.status_code
        except Exception as err:
            exc, response = err, JSONResponse(status_code=500, content={"detail": "Internal Server Error"})
        finally:
            REQUESTS_IN_PROGRESS.dec()
            elapsed = time.perf_counter() - start
            route = request.scope["route"].path if request.scope.get("route") else "unmatched"
            REQUEST_COUNT.labels(request.method, route, str(status)).inc()
            REQUEST_DURATION.labels(request.method, route).observe(elapsed)
            if request.url.path not in EXCLUDED_PATHS:
                ctx = trace.get_current_span().get_span_context()
                fields = {
                    "method": request.method,
                    "route": route,
                    "path": request.url.path,
                    "status": status,
                    "duration_ms": round(elapsed * 1000, 2),
                    "client_ip": request.client.host if request.client else "",
                }
                if ctx.is_valid:
                    fields.update(trace_id=f"{ctx.trace_id:032x}", span_id=f"{ctx.span_id:016x}")
                lvl = logging.ERROR if status >= 500 else (logging.WARNING if status >= 400 else logging.INFO)
                logger.log(lvl, "http_request", extra={"fields": fields}, exc_info=exc)
        # Use setdefault so a route-level header can override a default without being overwritten.
        for key, value in SECURITY_HEADERS.items():
            response.headers.setdefault(key, value)
        return response

    _configure_tracing(app)
