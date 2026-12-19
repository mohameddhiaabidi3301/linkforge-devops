"""LinkForge URL shortener API (Redis-backed; never fetches target URLs)."""

import os
import re
import secrets
from datetime import UTC, datetime, timedelta
from urllib.parse import urlparse

import redis
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse, RedirectResponse
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel, Field, field_validator
from redis.exceptions import RedisError

from app.observability import LINKS_CREATED, REDIRECTS_TOTAL, redis_span, setup_observability

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
ENABLE_DOCS = os.getenv("ENABLE_DOCS", "false").lower() == "true"
BASE_URL = os.getenv("BASE_URL", "").rstrip("/")
ALIAS_RE = re.compile(r"^[A-Za-z0-9_-]{3,32}$")
RESERVED = frozenset({"health", "ready", "metrics", "shorten", "stats", "docs", "redoc", "openapi"})
_d = "/docs" if ENABLE_DOCS else None
_r = "/redoc" if ENABLE_DOCS else None
_o = "/openapi.json" if ENABLE_DOCS else None
app = FastAPI(title="LinkForge", version="0.1.0", docs_url=_d, redoc_url=_r, openapi_url=_o)
setup_observability(app)
_redis: redis.Redis | None = None


def get_redis() -> redis.Redis:
    global _redis
    if _redis is None:
        _redis = redis.from_url(REDIS_URL, decode_responses=True, socket_connect_timeout=2, socket_timeout=2)
    return _redis


@app.exception_handler(RedisError)
def redis_error_handler(_req: Request, _exc: RedisError) -> JSONResponse:
    return JSONResponse(status_code=503, content={"status": "unavailable", "detail": "Storage unavailable"})


class ShortenRequest(BaseModel):
    url: str
    alias: str | None = None
    ttl_seconds: int | None = Field(default=None, ge=60, le=2_592_000)

    @field_validator("url")
    @classmethod
    def check_url(cls, value: str) -> str:
        url = value.strip()
        p = urlparse(url)
        if len(url) > 2048 or p.scheme not in {"http", "https"} or not p.netloc:
            raise ValueError("URL must be http/https with a valid host and <= 2048 chars")
        return url

    @field_validator("alias")
    @classmethod
    def check_alias(cls, value: str | None) -> str | None:
        if value is not None and (not ALIAS_RE.fullmatch(value) or value.lower() in RESERVED):
            raise ValueError("Alias must match ^[A-Za-z0-9_-]{3,32}$ and not be reserved")
        return value


def _save_link(client: redis.Redis, code: str, url: str, ttl: int | None) -> tuple[bool, datetime]:
    now = datetime.now(UTC)
    with redis_span("save_link"):
        if not client.set(f"clicks:{code}", 0, nx=True, ex=ttl):
            return False, now
        try:
            pipe = client.pipeline()
            pipe.hset(f"link:{code}", mapping={"url": url, "created_at": now.isoformat()})
            if ttl is not None:
                pipe.expire(f"link:{code}", ttl)
            pipe.execute()
        except RedisError:
            client.delete(f"clicks:{code}")
            raise
    return True, now


@app.post("/shorten", status_code=201)
def shorten_url(payload: ShortenRequest) -> dict[str, str | None]:
    client = get_redis()
    candidates = [payload.alias] if payload.alias else [secrets.token_urlsafe(5) for _ in range(5)]
    for code in candidates:
        saved, now = _save_link(client, code, payload.url, payload.ttl_seconds)
        if saved:
            LINKS_CREATED.inc()
            exp = (now + timedelta(seconds=payload.ttl_seconds)).isoformat() if payload.ttl_seconds else None
            return {"code": code, "short_path": f"/{code}", "expires_at": exp}
    status = 409 if payload.alias else 503
    raise HTTPException(status_code=status, detail="Alias already in use" if payload.alias else "Code collision")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
def ready() -> dict[str, str]:
    get_redis().ping()
    return {"status": "ready"}


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/stats/{code}")
def get_stats(code: str) -> dict[str, str | int | None]:
    client = get_redis()
    with redis_span("get_stats"):
        data = client.hgetall(f"link:{code}")
        ttl = client.ttl(f"link:{code}")
        clicks = int(client.get(f"clicks:{code}") or 0)
    if not data:
        raise HTTPException(status_code=404, detail="Link not found")
    exp = (datetime.now(UTC) + timedelta(seconds=ttl)).isoformat() if ttl > 0 else None
    return {"code": code, "url": data["url"], "clicks": clicks, "created_at": data["created_at"], "expires_at": exp}


@app.get("/{code}")
def redirect_link(code: str) -> RedirectResponse:
    client = get_redis()
    with redis_span("resolve_link"):
        url = client.hget(f"link:{code}", "url")
        if not url:
            raise HTTPException(status_code=404, detail="Link not found")
        client.incr(f"clicks:{code}")
    REDIRECTS_TOTAL.inc()
    return RedirectResponse(url=url, status_code=307)
