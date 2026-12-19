"""Shared pytest fixtures using fakeredis (no external services required)."""

import os

os.environ.setdefault("OTEL_SDK_DISABLED", "true")

import fakeredis
import pytest
from fastapi.testclient import TestClient

from app import main as app_main


@pytest.fixture()
def fake_redis() -> fakeredis.FakeRedis:
    server = fakeredis.FakeServer()
    return fakeredis.FakeRedis(server=server, decode_responses=True)


@pytest.fixture()
def client(fake_redis: fakeredis.FakeRedis, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(app_main, "_redis", fake_redis)
    return TestClient(app_main.app, follow_redirects=False)
