"""LinkForge observability: Prometheus metrics with low-cardinality route labels."""

import time
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from prometheus_client import Counter, Gauge, Histogram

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


def _route_template(request: Request) -> str:
    route = request.scope.get("route")
    return route.path if route is not None else "unmatched"


def setup_observability(app: FastAPI) -> None:
    """Attach HTTP metrics middleware using route-template labels only."""

    @app.middleware("http")
    async def observe_request(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        start = time.perf_counter()
        REQUESTS_IN_PROGRESS.inc()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            REQUESTS_IN_PROGRESS.dec()
            route = _route_template(request)
            REQUEST_COUNT.labels(request.method, route, str(status)).inc()
            REQUEST_DURATION.labels(request.method, route).observe(time.perf_counter() - start)
