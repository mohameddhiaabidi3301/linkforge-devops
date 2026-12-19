"""LinkForge URL shortener REST API."""

from datetime import datetime, timezone
import os
import secrets
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import JSONResponse, RedirectResponse
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel, field_validator
import redis
from redis.exceptions import RedisError

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
ENABLE_DOCS = os.getenv("ENABLE_DOCS", "false").lower() == "true"
BASE_URL = os.getenv("BASE_URL", "").rstrip("/")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
OTEL_EXPORTER_OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "")
OTEL_SDK_DISABLED = os.getenv("OTEL_SDK_DISABLED", "false").lower() == "true"
MAX_URL_LENGTH = 2048

app = FastAPI(
    title="LinkForge",
    version="0.1.0",
    docs_url="/docs" if ENABLE_DOCS else None,
    redoc_url="/redoc" if ENABLE_DOCS else None,
    openapi_url="/openapi.json" if ENABLE_DOCS else None,
)
_redis_client: redis.Redis | None = None


def get_redis() -> redis.Redis:
    """Return a lazily initialized Redis client."""
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(REDIS_URL, decode_responses=True, socket_connect_timeout=2, socket_timeout=2)
    return _redis_client


class ShortenRequest(BaseModel):
    url: str

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) > MAX_URL_LENGTH:
            raise ValueError(f"URL exceeds {MAX_URL_LENGTH} characters")
        parsed = urlparse(cleaned)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("URL must use http or https with a valid host")
        return cleaned


@app.post("/shorten", status_code=201)
def shorten_url(payload: ShortenRequest) -> dict[str, str | None]:
    """Create a short link (never fetches the target URL server-side)."""
    client = get_redis()
    code = secrets.token_urlsafe(5)
    created_at = datetime.now(timezone.utc).isoformat()
    client.hset(f"link:{code}", mapping={"url": payload.url, "created_at": created_at})
    client.set(f"clicks:{code}", 0)
    return {"code": code, "short_path": f"/{code}", "expires_at": None}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
def ready() -> Response:
    try:
        get_redis().ping()
    except RedisError:
        return JSONResponse(status_code=503, content={"status": "unavailable"})
    return JSONResponse(status_code=200, content={"status": "ready"})


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/stats/{code}")
def get_stats(code: str) -> dict[str, str | int | None]:
    client = get_redis()
    data = client.hgetall(f"link:{code}")
    if not data:
        raise HTTPException(status_code=404, detail="Link not found")
    return {
        "code": code,
        "url": data["url"],
        "clicks": int(client.get(f"clicks:{code}") or 0),
        "created_at": data["created_at"],
        "expires_at": None,
    }


@app.get("/{code}")
def redirect_link(code: str) -> RedirectResponse:
    """Increment clicks atomically and redirect with HTTP 307 (declared last)."""
    client = get_redis()
    url = client.hget(f"link:{code}", "url")
    if not url:
        raise HTTPException(status_code=404, detail="Link not found")
    client.incr(f"clicks:{code}")
    return RedirectResponse(url=url, status_code=307)
