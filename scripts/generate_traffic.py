#!/usr/bin/env python3
"""Generate sample LinkForge traffic (stdlib only) to populate metrics, logs, and traces."""

import argparse
import json
import random
import time
import urllib.error
import urllib.request

SAMPLE_URLS = [
    "https://example.com",
    "https://fastapi.tiangolo.com",
    "https://prometheus.io/docs/introduction/overview/",
    "https://kubernetes.io/docs/home/",
    "https://opentelemetry.io/docs/",
]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(_NoRedirect)


def _call(base: str, method: str, path: str, body: dict | None = None) -> tuple[int, str]:
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(f"{base}{path}", data=data, headers=headers, method=method)
    try:
        with OPENER.open(req, timeout=5) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode()


def main() -> None:
    parser = argparse.ArgumentParser(description="Send synthetic traffic to LinkForge.")
    parser.add_argument("--url", default="http://localhost:8000", help="Base URL of LinkForge API")
    parser.add_argument("--rounds", type=int, default=10, help="Number of traffic rounds")
    parser.add_argument("--delay", type=float, default=0.1, help="Seconds between requests")
    args = parser.parse_args()
    base = args.url.rstrip("/")
    codes: list[str] = []

    for i in range(1, args.rounds + 1):
        status, text = _call(base, "POST", "/shorten", {"url": random.choice(SAMPLE_URLS)})
        if status == 201:
            code = json.loads(text)["code"]
            codes.append(code)
            print(f"[{i}] POST /shorten -> {status} ({code})")
            r_status, _ = _call(base, "GET", f"/{code}")
            print(f"[{i}] GET /{code} -> {r_status}")
            s_status, _ = _call(base, "GET", f"/stats/{code}")
            print(f"[{i}] GET /stats/{code} -> {s_status}")
        if i % 3 == 0:
            nf_status, _ = _call(base, "GET", f"/missing-{i}")
            print(f"[{i}] GET /missing-{i} -> {nf_status}")
        if i % 4 == 0:
            bad_status, _ = _call(base, "POST", "/shorten", {"url": "javascript:alert(1)"})
            print(f"[{i}] POST /shorten (invalid) -> {bad_status}")
        time.sleep(args.delay)

    print(f"Done. Created {len(codes)} links.")


if __name__ == "__main__":
    main()
