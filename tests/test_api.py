"""Unit and integration tests for LinkForge API, validation, Redis storage, metrics, and JSON logs."""

import io
import json
import logging
from datetime import datetime
from unittest.mock import patch

import fakeredis
import pytest
from fastapi.testclient import TestClient
from redis.exceptions import ConnectionError as RedisConnectionError

from app import main as app_main
from app.observability import logger as app_logger


def _capture_json_logs(fn) -> list[dict]:
    buf = io.StringIO()
    handler = logging.StreamHandler(buf)
    handler.setFormatter(app_logger.handlers[0].formatter)
    app_logger.addHandler(handler)
    try:
        fn()
    finally:
        app_logger.removeHandler(handler)
    return [json.loads(line) for line in buf.getvalue().splitlines() if line.strip()]


def test_health_ok(client: TestClient) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_health_ok_when_redis_down(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    down = fakeredis.FakeRedis(decode_responses=True)
    with patch.object(down, "ping", side_effect=RedisConnectionError("down")):
        monkeypatch.setattr(app_main, "_redis", down)
        assert client.get("/health").status_code == 200


def test_ready_up(client: TestClient) -> None:
    resp = client.get("/ready")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ready"}


def test_ready_down(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    down = fakeredis.FakeRedis(decode_responses=True)
    with patch.object(down, "ping", side_effect=RedisConnectionError("down")):
        monkeypatch.setattr(app_main, "_redis", down)
        resp = client.get("/ready")
    assert resp.status_code == 503
    assert resp.json()["status"] == "unavailable"


def test_docs_disabled_by_default(client: TestClient) -> None:
    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 404


def test_shorten_valid_http_and_https(client: TestClient) -> None:
    r1 = client.post("/shorten", json={"url": "  http://example.com/path  "})
    assert r1.status_code == 201
    d1 = r1.json()
    assert d1["short_path"] == f"/{d1['code']}"
    assert d1["expires_at"] is None

    r2 = client.post("/shorten", json={"url": "https://fastapi.tiangolo.com/"})
    assert r2.status_code == 201
    assert r2.json()["code"] != d1["code"]


@pytest.mark.parametrize(
    "bad_url",
    [
        "javascript:alert(1)",
        "file:///etc/passwd",
        "https://",
        "ftp://example.com/file",
        "https://example.com/" + "a" * 2048,
    ],
)
def test_shorten_rejects_invalid_url(client: TestClient, bad_url: str) -> None:
    resp = client.post("/shorten", json={"url": bad_url})
    assert resp.status_code == 422


def test_custom_alias_and_duplicate_conflict(client: TestClient) -> None:
    r1 = client.post("/shorten", json={"url": "https://example.org", "alias": "My_Demo-1"})
    assert r1.status_code == 201
    assert r1.json()["code"] == "My_Demo-1"

    r2 = client.post("/shorten", json={"url": "https://example.net", "alias": "My_Demo-1"})
    assert r2.status_code == 409


@pytest.mark.parametrize("bad_alias", ["ab", "a" * 33, "bad alias", "bad$char", "health", "metrics", "stats"])
def test_shorten_rejects_invalid_or_reserved_alias(client: TestClient, bad_alias: str) -> None:
    resp = client.post("/shorten", json={"url": "https://example.com", "alias": bad_alias})
    assert resp.status_code == 422


def test_ttl_expiry_sets_both_keys_and_expires_at(client: TestClient, fake_redis: fakeredis.FakeRedis) -> None:
    resp = client.post("/shorten", json={"url": "https://example.com/ttl", "alias": "ttl-link", "ttl_seconds": 120})
    assert resp.status_code == 201
    exp = resp.json()["expires_at"]
    assert exp is not None
    datetime.fromisoformat(exp)
    assert 0 < fake_redis.ttl("link:ttl-link") <= 120
    assert 0 < fake_redis.ttl("clicks:ttl-link") <= 120

    # Simulate expiry
    fake_redis.delete("link:ttl-link", "clicks:ttl-link")
    assert client.get("/ttl-link").status_code == 404
    assert client.get("/stats/ttl-link").status_code == 404


@pytest.mark.parametrize("bad_ttl", [0, 59, 2_592_001])
def test_shorten_rejects_out_of_range_ttl(client: TestClient, bad_ttl: int) -> None:
    resp = client.post("/shorten", json={"url": "https://example.com", "ttl_seconds": bad_ttl})
    assert resp.status_code == 422


def test_random_code_collision_retry_and_exhaustion(client: TestClient, fake_redis: fakeredis.FakeRedis) -> None:
    with patch("app.main.secrets.token_urlsafe", side_effect=["dup1234", "dup1234", "uniq567", "uniq567", "uniq567"]):
        fake_redis.set("clicks:dup1234", 0)
        ok = client.post("/shorten", json={"url": "https://example.com/retry"})
    assert ok.status_code == 201
    assert ok.json()["code"] == "uniq567"

    with patch("app.main.secrets.token_urlsafe", return_value="dup1234"):
        fail = client.post("/shorten", json={"url": "https://example.com/fail"})
    assert fail.status_code == 503


def test_save_link_rolls_back_click_key_on_redis_error(client: TestClient, fake_redis: fakeredis.FakeRedis) -> None:
    with patch.object(fake_redis, "pipeline", side_effect=RedisConnectionError("boom")):
        resp = client.post("/shorten", json={"url": "https://example.com", "alias": "rollback1"})
    assert resp.status_code == 503
    assert fake_redis.exists("clicks:rollback1") == 0


def test_redirect_307_and_stats_click_counter(client: TestClient) -> None:
    client.post("/shorten", json={"url": "https://example.com/target", "alias": "go-there"})
    r1 = client.get("/go-there")
    r2 = client.get("/go-there")
    assert r1.status_code == 307
    assert r1.headers["location"] == "https://example.com/target"
    assert r2.status_code == 307

    stats = client.get("/stats/go-there")
    assert stats.status_code == 200
    data = stats.json()
    assert data["code"] == "go-there"
    assert data["url"] == "https://example.com/target"
    assert data["clicks"] == 2
    assert data["expires_at"] is None
    datetime.fromisoformat(data["created_at"])


def test_unknown_code_returns_404_without_orphan_clicks(client: TestClient, fake_redis: fakeredis.FakeRedis) -> None:
    assert client.get("/nope999").status_code == 404
    assert client.get("/stats/nope999").status_code == 404
    assert fake_redis.exists("clicks:nope999") == 0


def test_metrics_uses_route_templates_not_raw_codes(client: TestClient) -> None:
    client.post("/shorten", json={"url": "https://example.com", "alias": "secret-alias-42"})
    client.get("/secret-alias-42")
    client.get("/stats/secret-alias-42")
    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    body = metrics.text
    assert 'http_requests_total{method="POST",path="/shorten",status="201"}' in body
    assert 'http_requests_total{method="GET",path="/{code}",status="307"}' in body
    assert 'http_requests_total{method="GET",path="/stats/{code}",status="200"}' in body
    assert "http_request_duration_seconds_bucket" in body
    assert "http_requests_in_progress" in body
    assert "links_created_total" in body
    assert "redirects_total" in body
    assert "secret-alias-42" not in body


def test_json_logs_structure_levels_and_exclusions(client: TestClient) -> None:
    def _run() -> None:
        client.get("/health")
        client.get("/ready")
        client.get("/metrics")
        client.post("/shorten", json={"url": "https://example.com", "alias": "log-ok"})
        client.get("/log-ok")
        client.get("/missing-log-test")

    entries = _capture_json_logs(_run)
    assert [e["path"] for e in entries] == ["/shorten", "/log-ok", "/missing-log-test"]
    for entry in entries:
        datetime.fromisoformat(entry["timestamp"])
        assert {"level", "message", "method", "route", "path", "status", "duration_ms", "client_ip"} <= entry.keys()
    assert entries[0]["level"] == "INFO"
    assert entries[1]["route"] == "/{code}"
    assert entries[2]["level"] == "WARNING"
    assert entries[2]["status"] == 404


def test_json_log_records_exception_on_500() -> None:
    from fastapi import FastAPI

    from app.observability import setup_observability

    temp_app = FastAPI()
    setup_observability(temp_app)

    @temp_app.get("/boom")
    def boom() -> None:
        raise RuntimeError("kaboom")

    temp_client = TestClient(temp_app, raise_server_exceptions=False)
    entries = _capture_json_logs(lambda: temp_client.get("/boom"))
    assert len(entries) == 1
    assert entries[0]["level"] == "ERROR"
    assert entries[0]["status"] == 500
    assert "RuntimeError: kaboom" in entries[0]["exception"]


def test_security_headers_present_on_500() -> None:
    from fastapi import FastAPI

    from app.observability import SECURITY_HEADERS, setup_observability

    temp_app = FastAPI()
    setup_observability(temp_app)

    @temp_app.get("/boom-headers")
    def boom_headers() -> None:
        raise RuntimeError("kaboom")

    temp_client = TestClient(temp_app, raise_server_exceptions=False)
    resp = temp_client.get("/boom-headers")
    assert resp.status_code == 500
    for header, value in SECURITY_HEADERS.items():
        assert resp.headers.get(header.lower()) == value


def test_security_headers_present(client: TestClient) -> None:
    resp = client.post("/shorten", json={"url": "https://example.com/sec", "alias": "sec-hdrs"})
    assert resp.status_code == 201
    expected = {
        "x-content-type-options": "nosniff",
        "x-frame-options": "DENY",
        "referrer-policy": "no-referrer",
        "cross-origin-resource-policy": "same-origin",
        "cross-origin-opener-policy": "same-origin",
        "permissions-policy": "geolocation=(), microphone=(), camera=(), interest-cohort=(), payment=(), usb=()",
        "cache-control": "no-store",
        "content-security-policy": "default-src 'none'; frame-ancestors 'none'",
    }
    for header, value in expected.items():
        assert resp.headers.get(header) == value

    # Redirect and error responses should also carry hardening headers
    redir = client.get("/sec-hdrs")
    assert redir.status_code == 307
    assert redir.headers.get("x-content-type-options") == "nosniff"
    assert redir.headers.get("cross-origin-resource-policy") == "same-origin"
    nf = client.get("/no-such-code-sec")
    assert nf.status_code == 404
    assert nf.headers.get("cache-control") == "no-store"
