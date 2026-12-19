#!/usr/bin/env python3
"""Manual end-to-end verification of LinkForge REST API against a running Redis instance."""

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


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(_NoRedirect)


def _req(base: str, method: str, path: str, body: dict | None = None) -> tuple[int, dict, str]:
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    request = urllib.request.Request(f"{base}{path}", data=data, headers=headers, method=method)
    try:
        with OPENER.open(request, timeout=5) as resp:
            return resp.status, dict(resp.headers), resp.read().decode()
    except urllib.error.HTTPError as err:
        return err.code, dict(err.headers), err.read().decode()


def _wait_up(base: str) -> None:
    for _ in range(30):
        try:
            code, _, _ = _req(base, "GET", "/health")
            if code == 200:
                return
        except OSError:
            pass
        time.sleep(0.2)
    raise RuntimeError("API did not start in time")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify LinkForge API against live Redis.")
    parser.add_argument("--redis-url", default="redis://127.0.0.1:16379/0")
    parser.add_argument("--port", type=int, default=18000)
    args = parser.parse_args()
    base = f"http://127.0.0.1:{args.port}"

    env = {**os.environ, "REDIS_URL": args.redis_url, "ENABLE_DOCS": "false", "OTEL_SDK_DISABLED": "true"}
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
    )
    try:
        _wait_up(base)
        checks = [
            ("GET /health", "GET", "/health", None, 200),
            ("GET /ready (Redis UP)", "GET", "/ready", None, 200),
            ("GET /docs (disabled)", "GET", "/docs", None, 404),
            ("GET /openapi.json (disabled)", "GET", "/openapi.json", None, 404),
            ("POST /shorten valid", "POST", "/shorten", {"url": "https://example.com/a"}, 201),
            (
                "POST /shorten alias+TTL",
                "POST",
                "/shorten",
                {"url": "https://example.org", "alias": "my-demo_1", "ttl_seconds": 120},
                201,
            ),
            ("POST /shorten dup alias", "POST", "/shorten", {"url": "https://example.org", "alias": "my-demo_1"}, 409),
            ("POST /shorten javascript:", "POST", "/shorten", {"url": "javascript:alert(1)"}, 422),
            ("POST /shorten file://", "POST", "/shorten", {"url": "file:///etc/passwd"}, 422),
            ("POST /shorten no host", "POST", "/shorten", {"url": "https://"}, 422),
            ("POST /shorten >2048", "POST", "/shorten", {"url": "https://example.com/" + "a" * 2048}, 422),
            ("POST /shorten bad alias", "POST", "/shorten", {"url": "https://example.com", "alias": "ab"}, 422),
            (
                "POST /shorten reserved alias",
                "POST",
                "/shorten",
                {"url": "https://example.com", "alias": "health"},
                422,
            ),
            ("POST /shorten ttl too low", "POST", "/shorten", {"url": "https://example.com", "ttl_seconds": 30}, 422),
            (
                "POST /shorten ttl too high",
                "POST",
                "/shorten",
                {"url": "https://example.com", "ttl_seconds": 3_000_000},
                422,
            ),
            ("GET /my-demo_1 redirect", "GET", "/my-demo_1", None, 307),
            ("GET /stats/my-demo_1", "GET", "/stats/my-demo_1", None, 200),
            ("GET /does-not-exist", "GET", "/does-not-exist", None, 404),
            ("GET /metrics", "GET", "/metrics", None, 200),
        ]
        failed = 0
        for name, method, path, body, expected in checks:
            code, headers, text = _req(base, method, path, body)
            ok = code == expected
            failed += 0 if ok else 1
            extra = ""
            if path == "/my-demo_1" and method == "GET":
                extra = f" location={headers.get('location')}"
            elif path == "/metrics":
                extra = f" content_type={headers.get('content-type')} bytes={len(text)}"
            elif len(text) < 220:
                extra = f" body={text}"
            print(f"{'PASS' if ok else 'FAIL'} [{code}/{expected}] {name}{extra}")
        return failed
    finally:
        proc.terminate()
        proc.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
