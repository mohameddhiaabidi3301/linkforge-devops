"""Tracing tests verifying log correlation, traceparent propagation, and excluded paths."""

import io
import json
import logging

from fastapi import FastAPI
from fastapi.testclient import TestClient
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.observability import _configure_tracing, redis_span, setup_observability
from app.observability import logger as app_logger


def _make_traced_app(monkeypatch) -> tuple[TestClient, InMemorySpanExporter]:
    monkeypatch.setenv("OTEL_SDK_DISABLED", "false")
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))

    temp_app = FastAPI()

    @temp_app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @temp_app.get("/ready")
    def ready() -> dict[str, str]:
        return {"status": "ready"}

    @temp_app.get("/metrics")
    def metrics() -> str:
        return "ok"

    @temp_app.post("/shorten")
    def shorten() -> dict[str, str]:
        with redis_span("save_link"):
            return {"code": "abc"}

    monkeypatch.setattr("app.observability.TracerProvider", lambda resource=None: provider)
    monkeypatch.setattr("app.observability.BatchSpanProcessor", lambda _exp: SimpleSpanProcessor(exporter))
    monkeypatch.setattr("app.observability.OTLPSpanExporter", lambda endpoint: None)
    monkeypatch.setattr("app.observability.trace.set_tracer_provider", lambda _p: None)
    setup_observability(temp_app)
    return TestClient(temp_app), exporter


def test_trace_id_in_log_matches_span(monkeypatch) -> None:
    client, exporter = _make_traced_app(monkeypatch)
    buf = io.StringIO()
    handler = logging.StreamHandler(buf)
    handler.setFormatter(app_logger.handlers[0].formatter)
    app_logger.addHandler(handler)
    try:
        resp = client.post("/shorten")
    finally:
        app_logger.removeHandler(handler)

    assert resp.status_code == 200
    entries = [json.loads(line) for line in buf.getvalue().splitlines() if line.strip()]
    assert len(entries) == 1
    spans = exporter.get_finished_spans()
    assert spans
    span_trace_ids = {f"{s.context.trace_id:032x}" for s in spans}
    assert entries[0]["trace_id"] in span_trace_ids
    assert len(entries[0]["span_id"]) == 16


def test_incoming_traceparent_continued(monkeypatch) -> None:
    client, exporter = _make_traced_app(monkeypatch)
    parent_trace_id = "4bf92f3577b34da6a3ce929d0e0e4736"
    traceparent = f"00-{parent_trace_id}-00f067aa0ba902b7-01"
    resp = client.post("/shorten", headers={"traceparent": traceparent})
    assert resp.status_code == 200
    spans = exporter.get_finished_spans()
    assert spans
    assert all(f"{s.context.trace_id:032x}" == parent_trace_id for s in spans)


def test_health_ready_metrics_not_traced(monkeypatch) -> None:
    client, exporter = _make_traced_app(monkeypatch)
    assert client.get("/health").status_code == 200
    assert client.get("/ready").status_code == 200
    assert client.get("/metrics").status_code == 200
    assert exporter.get_finished_spans() == ()


def test_configure_tracing_respects_disabled_flag(monkeypatch) -> None:
    monkeypatch.setenv("OTEL_SDK_DISABLED", "true")
    called = False
    monkeypatch.setattr(
        "app.observability.FastAPIInstrumentor.instrument_app",
        lambda *_a, **_kw: (_ for _ in ()).throw(AssertionError("should not instrument")),
    )
    _configure_tracing(FastAPI())
    assert not called
