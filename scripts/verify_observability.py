#!/usr/bin/env python3
"""Manual end-to-end verification of metrics, JSON logs, and Jaeger traces."""

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TRACE_ID = "4bf92f3577b34da6a3ce929d0e0e4736"
PARENT_SPAN = "00f067aa0ba902b7"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(_NoRedirect)


def _call(
    url: str, method: str = "GET", body: dict | None = None, extra_headers: dict | None = None
) -> tuple[int, str]:
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    if extra_headers:
        headers.update(extra_headers)
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with OPENER.open(request, timeout=5) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode()


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify LinkForge observability against live Redis + Jaeger.")
    parser.add_argument("--redis-url", default="redis://127.0.0.1:16379/0")
    parser.add_argument("--otlp-endpoint", default="http://127.0.0.1:14318")
    parser.add_argument("--jaeger-url", default="http://127.0.0.1:16686")
    parser.add_argument("--port", type=int, default=18001)
    args = parser.parse_args()
    base = f"http://127.0.0.1:{args.port}"

    env = {
        **os.environ,
        "REDIS_URL": args.redis_url,
        "OTEL_EXPORTER_OTLP_ENDPOINT": args.otlp_endpoint,
        "OTEL_SDK_DISABLED": "false",
        "ENABLE_DOCS": "false",
        "LOG_LEVEL": "INFO",
    }
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(args.port),
            "--no-access-log",
        ],
        cwd=REPO,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        for _ in range(30):
            try:
                status, _ = _call(f"{base}/health")
                if status == 200:
                    break
            except OSError:
                pass
            time.sleep(0.2)

        _call(f"{base}/health")
        _call(f"{base}/ready")
        status, body = _call(
            f"{base}/shorten",
            "POST",
            {"url": "https://example.com/traced", "alias": "traced-1"},
            {"traceparent": f"00-{TRACE_ID}-{PARENT_SPAN}-01"},
        )
        print(f"Shorten with traceparent -> {status} {body}")
        _call(f"{base}/traced-1")
        _call(f"{base}/stats/traced-1")
        _call(f"{base}/missing-code-999")
        _call(f"{base}/shorten", "POST", {"url": "javascript:alert(1)"})
        _, metrics = _call(f"{base}/metrics")

        time.sleep(6.5)

        print("\n=== /metrics sample ===")
        for line in metrics.splitlines():
            prefixes = (
                "http_requests_total{",
                "http_request_duration_seconds_count{",
                "links_created_total",
                "redirects_total",
                "http_requests_in_progress",
            )
            if line.startswith(prefixes):
                print(line)

        print("\n=== Jaeger trace check ===")
        jstatus, jbody = _call(f"{args.jaeger_url}/api/traces?service=linkforge&limit=10")
        traces = json.loads(jbody).get("data", [])
        print(f"Jaeger HTTP {jstatus}, traces returned: {len(traces)}")
        matched = [t for t in traces if t.get("traceID") == TRACE_ID]
        print(f"Propagated traceparent ({TRACE_ID}) found in Jaeger: {len(matched) > 0}")
        if matched:
            print(f"Spans in propagated trace: {sorted({sp['operationName'] for sp in matched[0]['spans']})}")
        all_ops = {sp["operationName"] for t in traces for sp in t["spans"]}
        print(
            f"Excluded paths traced: {[p for p in ('/health', '/ready', '/metrics') if any(p in op for op in all_ops)]}"
        )
        return 0
    finally:
        proc.terminate()
        out, _ = proc.communicate(timeout=5)
        print("\n=== Structured JSON stdout logs ===")
        for line in out.splitlines():
            if line.strip().startswith("{"):
                print(line)
        json_paths = [json.loads(ln).get("path") for ln in out.splitlines() if ln.strip().startswith("{")]
        print(f"\nExcluded paths logged: {[p for p in json_paths if p in ('/health', '/ready', '/metrics')]}")


if __name__ == "__main__":
    raise SystemExit(main())
