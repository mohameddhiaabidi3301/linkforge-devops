# LinkForge (`linkforge-devops`)

[![CI](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/workflows/ci.yml/badge.svg)](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/workflows/ci.yml)
[![CD](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/workflows/cd.yml/badge.svg)](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/workflows/cd.yml)

**LinkForge** is a minimal, Redis-backed URL shortener REST API built with Python 3.12 and FastAPI as an end-to-end DevOps/SRE project covering version control workflow, automated testing, containerization, CI/CD, Kubernetes (Kind), observability (metrics, structured logs, distributed tracing), and security scanning (SAST, container/IaC scanning, DAST).

- **Repository:** https://github.com/mohameddhiaabidi3301/linkforge-devops
- **Docker Hub:** https://hub.docker.com/r/dhia1958/linkforge
- **Project Board:** https://github.com/users/mohameddhiaabidi3301/projects/1

---

## Architecture Overview

See [docs/architecture.md](docs/architecture.md) for the full CI/CD flow and request sequence diagrams.

```mermaid
flowchart LR
    Client["Client (curl / PowerShell)"] --> API["LinkForge API (2 replicas)<br/>FastAPI + Uvicorn :8000<br/>non-root UID 10001"]
    API -->|"HSET / SET NX / INCR / EXPIRE"| Redis[("Redis 7.4<br/>Shared State :6379")]
    API -.->|"OTLP/HTTP :4318"| Jaeger["Jaeger 1.76<br/>UI :16686"]
    Prom["Prometheus v3.17<br/>:9090 (Compose)"] -->|"Scrape /metrics (5s)"| API
    Grafana["Grafana 13.4<br/>:3000 (Compose)"] -->|"PromQL"| Prom
```

---

## Features & Design Decisions

- **Shared Redis state:** No in-memory dict; multiple replicas serve the same links and increment clicks atomically (`INCR`).
- **Custom alias & TTL support:** Optional alias (`^[A-Za-z0-9_-]{3,32}$`, reserved route protection, `409` on conflict) and optional expiry (`60` s to `30` days) applied to both `link:{code}` and `clicks:{code}` keys.
- **Collision-safe random codes:** `secrets.token_urlsafe(5)` claimed atomically with `SET clicks:{code} 0 NX [EX ttl]`.
- **SSRF prevention:** Target URLs are strictly validated (`http`/`https`, host required, max `2048` chars) and **never** fetched server-side.
- **Three observability pillars:** Prometheus metrics (route-template labels), single-line JSON stdout logs with `trace_id`/`span_id`, and OpenTelemetry tracing exported to Jaeger (both in Compose and inside Kubernetes/Kind).
- **Hardened delivery:** Pinned dependencies, pinned GitHub Action commit SHAs, pinned container image tags, non-root UID/GID `10001`, read-only root filesystem in K8s, `/docs` disabled by default (`ENABLE_DOCS=false`).

### Code Size (Line Counts)

| File | Raw lines (`wc -l`) | Non-blank, non-comment LOC |
|---|---:|---:|
| `app/__init__.py` | `TODO-LINECOUNT` | `TODO-LINECOUNT` |
| `app/main.py` | `TODO-LINECOUNT` | `TODO-LINECOUNT` |
| `app/observability.py` | `TODO-LINECOUNT` | `TODO-LINECOUNT` |
| **Total** | **`TODO-LINECOUNT`** | **`TODO-LINECOUNT`** |

> Line counts are intentionally marked `TODO-LINECOUNT` until the slimming refactor (Issue [#26](https://github.com/mohameddhiaabidi3301/linkforge-devops/issues/26)) is completed.

---

## Prerequisites

- **Git** (`2.x`) and **GitHub CLI (`gh`)** (authenticated if working with PRs/issues)
- **Python 3.12** (recommended via `uv python install 3.12` on Linux or `winget install Python.Python.3.12` on Windows)
- **Docker** + **Docker Compose** (v2+)
- **kubectl** and **kind** (for local Kubernetes deployment)

---

## Local Setup & Development

### Linux / macOS (`bash`)

```bash
git clone https://github.com/mohameddhiaabidi3301/linkforge-devops.git
cd linkforge-devops

# Create Python 3.12 virtual environment and install dev dependencies
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements-dev.txt

# Lint, format check, SAST, and unit/integration tests (no external Redis needed)
ruff check .
ruff format --check .
bandit -r app -ll
pytest --cov=app --cov-report=term-missing --cov-fail-under=85

# Run locally (requires a reachable Redis instance)
docker run -d --name lf-redis --rm -p 127.0.0.1:6379:6379 redis:7.4-alpine
export REDIS_URL="redis://127.0.0.1:6379/0"
export OTEL_SDK_DISABLED="true"
uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

### Windows 11 (`PowerShell`)

```powershell
git clone https://github.com/mohameddhiaabidi3301/linkforge-devops.git
Set-Location linkforge-devops

py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt

ruff check .
ruff format --check .
bandit -r app -ll
pytest --cov=app --cov-report=term-missing --cov-fail-under=85

docker run -d --name lf-redis --rm -p 127.0.0.1:6379:6379 redis:7.4-alpine
$env:REDIS_URL = "redis://127.0.0.1:6379/0"
$env:OTEL_SDK_DISABLED = "true"
uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

### Environment Variables

| Variable | Default | Purpose |
|---|---|---|
| `REDIS_URL` | `redis://redis:6379/0` | Redis connection URI |
| `ENABLE_DOCS` | `false` | Enables `/docs`, `/redoc`, `/openapi.json` (kept `false` in hardened runtime; enabled only in ephemeral CI/CD ZAP OpenAPI scans) |
| `LOG_LEVEL` | `INFO` | JSON logger level |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | `http://jaeger:4318` | OTLP/HTTP trace collector endpoint |
| `OTEL_SDK_DISABLED` | `false` | Set `true` to disable tracing (used in unit tests and CI) |
| `BASE_URL` | `""` | Optional base URL metadata |

---

## API Reference (with Real Sample Responses)

Note: the generic catch-all route `GET /{code}` is registered **last** so static routes (`/health`, `/ready`, `/metrics`, `/shorten`, `/stats/{code}`) always take precedence.

### 1. `POST /shorten` — Create a short link

- Body: `{"url": "https://...", "alias": "optional-custom", "ttl_seconds": optional int (60..2592000)}`
- Validation: `http`/`https` only, host required, URL `<= 2048` chars, alias regex `^[A-Za-z0-9_-]{3,32}$` (reserved names rejected with `422`, duplicate alias returns `409`).

**bash (`curl`)**
```bash
curl -sS -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.org","alias":"my-demo_1","ttl_seconds":120}'
```

**PowerShell**
```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/shorten" `
  -ContentType "application/json" `
  -Body '{"url":"https://example.org","alias":"my-demo_1","ttl_seconds":120}'
```

**Real response (`201 Created`)**
```json
{"code":"my-demo_1","short_path":"/my-demo_1","expires_at":"2026-12-19T16:12:02.035415+00:00"}
```

Duplicate alias (`409 Conflict`):
```json
{"detail":"Alias already in use"}
```

### 2. `GET /{code}` — Redirect (HTTP `307`) and increment clicks

Returns `307 Temporary Redirect` (not `301`, so browsers do not cache redirects permanently and bypass click counting / TTL expiry). Unknown or expired codes return `404`.

**bash (`curl`)**
```bash
curl -sS -i http://localhost:8000/my-demo_1
```

**PowerShell**
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/my-demo_1" -MaximumRedirection 0 -SkipHttpErrorCheck
```

**Real response (`307 Temporary Redirect`)**
```text
HTTP/1.1 307 Temporary Redirect
location: https://example.org
```

### 3. `GET /stats/{code}` — Link metadata and click count

**bash (`curl`)**
```bash
curl -sS http://localhost:8000/stats/my-demo_1
```

**PowerShell**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/stats/my-demo_1"
```

**Real response (`200 OK`)**
```json
{"code":"my-demo_1","url":"https://example.org","clicks":1,"created_at":"2026-12-19T16:10:02.035415+00:00","expires_at":"2026-12-19T16:12:02.045987+00:00"}
```

### 4. `GET /health` — Liveness probe (no Redis dependency)

**bash (`curl`) / PowerShell**
```bash
curl -sS http://localhost:8000/health
```
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/health"
```
**Real response (`200 OK`)**
```json
{"status":"ok"}
```

### 5. `GET /ready` — Readiness probe (pings Redis)

**bash (`curl`) / PowerShell**
```bash
curl -sS http://localhost:8000/ready
```
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/ready"
```
**Real responses (`200 OK` / `503 Service Unavailable`)**
```json
{"status":"ready"}
```
```json
{"status":"unavailable","detail":"Storage unavailable"}
```

### 6. `GET /metrics` — Prometheus exposition format

**bash (`curl`) / PowerShell**
```bash
curl -sS http://localhost:8000/metrics
```
```powershell
(Invoke-WebRequest -Uri "http://localhost:8000/metrics").Content
```
**Real sample lines (`200 OK`)**
```text
http_requests_total{method="GET",path="/health",status="200"} 2.0
http_requests_total{method="GET",path="/ready",status="200"} 1.0
http_requests_total{method="POST",path="/shorten",status="201"} 1.0
http_requests_total{method="GET",path="/{code}",status="307"} 1.0
http_requests_total{method="GET",path="/stats/{code}",status="200"} 1.0
http_requests_total{method="GET",path="/{code}",status="404"} 1.0
http_requests_total{method="POST",path="/shorten",status="422"} 1.0
http_requests_in_progress 1.0
links_created_total 1.0
redirects_total 1.0
```

---

## Docker Usage

The multi-stage `Dockerfile` uses pinned `python:3.12.16-slim-bookworm`, runs `apt-get upgrade`, installs wheels via BuildKit bind mount, runs as non-root `appuser` (`UID/GID 10001`), uses a Python-based `HEALTHCHECK` (no `curl`), and launches Uvicorn with `--no-access-log`.

- **Image size:** **53.86 MB compressed on Docker Hub** (`latest` / OTel builds; `50.63 MB` pre-OTel), **about 240 MB unpacked on disk**.

```bash
# Build locally
docker build -t linkforge:local .

# Confirm non-root UID/GID
docker run --rm linkforge:local id
# uid=10001(appuser) gid=10001(appuser) groups=10001(appuser)

# Push (automated by CI on push to main)
docker tag linkforge:local dhia1958/linkforge:latest
docker push dhia1958/linkforge:latest
```

---

## Docker Compose Stack (Local Observability)

Copy `.env.example` to `.env` and set a strong `GRAFANA_ADMIN_PASSWORD` (`.env` is git-ignored):

```bash
cp .env.example .env
# Edit .env, then start all 5 services:
docker compose up -d --build
docker compose ps

# Generate sample traffic (stdlib only) to populate dashboards & traces
python3 scripts/generate_traffic.py --url http://127.0.0.1:8000 --rounds 12 --delay 0.1
```

| Service | Image (pinned) | URL | Notes |
|---|---|---|---|
| **API** | `linkforge:local` | http://localhost:8000 | REST API + `/metrics` |
| **Prometheus** | `prom/prometheus:v3.17.0` | http://localhost:9090 | Targets: `/targets` (scrapes `api:8000` every 5s) |
| **Grafana** | `grafana/grafana:13.4.0` | http://localhost:3000 | Auto-provisioned **LinkForge Overview** dashboard (8 panels); password from `.env` |
| **Jaeger** | `jaegertracing/all-in-one:1.76.0` | http://localhost:16686 | Select service `linkforge` (OTLP gRPC `4317`, HTTP `4318`) |
| **Redis** | `redis:7.4-alpine` | internal `:6379` | Named volume `redis-data`, healthchecked |

Stop the stack when finished:
```bash
docker compose down
```

---

## Kubernetes Deployment (Kind + Kustomize)

`k8s/kind-config.yaml` maps container ports `80`/`443` to unprivileged host ports **`8880`/`8443`** so Kind works without root privileges or conflicts on busy `8080` ports.

```bash
# 1. Create Kind cluster
kind create cluster --name linkforge --config k8s/kind-config.yaml

# 2. Build local image & load into Kind (or pull published SHA tag in deployment.yaml)
docker build -t linkforge:local .
kind load docker-image linkforge:local --name linkforge

# 3. Deploy all Kustomize manifests (namespace, configmap, redis, jaeger, api, service, pdb, optional extras)
kubectl apply -k k8s/
kubectl -n linkforge rollout status deploy/redis deploy/jaeger deploy/linkforge --timeout=180s
kubectl -n linkforge get pods,svc,pdb -o wide

# 4. Run automated smoke tests (health, ready, shorten, 307, clicks == 1, metrics, 2-pod shared Redis)
bash scripts/smoke_test.sh

# 5. Access API or Jaeger UI locally
kubectl -n linkforge port-forward svc/linkforge 8000:8000
kubectl -n linkforge port-forward svc/jaeger 16686:16686
```

**PowerShell:** the same `kind`, `docker`, and `kubectl` commands run identically. For the smoke test, run it in Git Bash/WSL or call endpoints directly after `kubectl -n linkforge port-forward svc/linkforge 8000:8000`.

### Optional Bonus Manifests on Stock Kind
- `k8s/ingress.yaml`: accepted by the API (`host: linkforge.local`, `ADDRESS` empty until `ingress-nginx` is installed).
- `k8s/hpa.yaml`: accepted by the API (`cpu: <unknown>/70%` until `metrics-server` is installed).
- `k8s/networkpolicy.yaml`: 3 policies accepted by the API, **not enforced** by Kind's default `kindnet` CNI (requires Calico/Cilium).

### Clean up Kind cluster
```bash
kind delete cluster --name linkforge
```

---

## CI/CD Pipelines (GitHub Actions)

Both workflows use least-privilege `permissions: contents: read`, concurrency cancellation, and **commit-SHA-pinned** actions.

- **CI (`.github/workflows/ci.yml`):** triggers on pushes to `main` and all pull requests.
  1. `Lint & Test`: `ruff check .`, `ruff format --check .`, `pytest --cov=app --cov-fail-under=85` (uploads `coverage.xml` + `junit.xml`).
  2. `SAST (Bandit)`: `bandit -r app -ll` failing on Medium+ severity (uploads JSON + txt).
  3. `Build & Trivy Scan`: Docker Buildx (GHA cache), Trivy image scan (**fails on fixable HIGH/CRITICAL**, uploads table + SARIF), `trivy config` on `Dockerfile` and `k8s/`.
  4. `DAST (OWASP ZAP)`: starts ephemeral Redis + API (`ENABLE_DOCS=true` **only** in this job so `/openapi.json` is reachable), runs ZAP Baseline + ZAP API Scan with `.zap/rules.tsv`.
  5. `Publish to Docker Hub` (`main` pushes only): pushes `dhia1958/linkforge:<git-sha>` and `:latest` with provenance & SBOM attestations.
- **CD (`.github/workflows/cd.yml`):** triggers via `workflow_run` after successful `CI` on `main` (and `workflow_dispatch`).
  1. Spins up an ephemeral Kind cluster (`helm/kind-action`).
  2. Builds the triggering commit image, `kind load`s it, overrides the image in a temporary Kustomize copy (`kustomize edit set image`), and applies `k8s/`.
  3. Runs `scripts/smoke_test.sh` (including 2-pod shared Redis check).
  4. Temporarily sets `ENABLE_DOCS=true` only in the ephemeral CD cluster and runs ZAP API Scan against the deployed service.
  5. Dumps `kubectl describe`/logs on failure, uploads artifacts (`cd-smoke-test`, `cd-zap-api-report`), and **always** deletes the Kind cluster.

Branch protection is enabled on `main` (PR required, 4 strict required checks: `Lint & Test`, `SAST (Bandit)`, `Build & Trivy Scan`, `DAST (OWASP ZAP)`, no force-push, no deletions).

---

## Observability Guide

### 1. Metrics (Prometheus)
- `http_requests_total{method,path,status}` (Counter)
- `http_request_duration_seconds{method,path}` (Histogram, buckets `5 ms` – `5 s`)
- `http_requests_in_progress` (Gauge)
- `links_created_total` (Counter)
- `redirects_total` (Counter)

**Why route templates avoid cardinality explosion:** If `path` recorded raw URLs like `/abc123` or `/missing-999`, every unique short code would create a new Prometheus time series, causing unbounded memory growth in Prometheus. Using FastAPI's route template (`/{code}`, `/stats/{code}`, `/shorten`, `unmatched`) keeps series count fixed and bounded regardless of traffic.

### 2. Structured JSON Logs (stdout)
Uvicorn runs with `--no-access-log` to avoid duplicate entries. `/health`, `/ready`, and `/metrics` are excluded from request logs. Real sample from a Kind pod:

```json
{"timestamp": "2026-12-19T17:18:41.390740+00:00", "level": "INFO", "message": "http_request", "method": "POST", "route": "/shorten", "path": "/shorten", "status": 201, "duration_ms": 1.69, "client_ip": "127.0.0.1", "trace_id": "d60fb5990599d964d9c4523cea3f62be", "span_id": "e0a1fbc80fdb9b0a"}
```

### 3. Distributed Tracing (OpenTelemetry → Jaeger)
- Service name: `linkforge`; exports spans over OTLP/HTTP (`4318`).
- Honors incoming W3C `traceparent` headers.
- Wraps Redis operations in custom child spans (`redis.save_link`, `redis.get_stats`, `redis.resolve_link`).
- The log line above correlates directly to Jaeger trace `d60fb5990599d964d9c4523cea3f62be`, containing spans `['POST /shorten', 'POST /shorten http receive', 'POST /shorten http send', 'redis.save_link']`.
- Excluded paths: `/health`, `/ready`, `/metrics`. Disable via `OTEL_SDK_DISABLED=true`.

---

## Security & Scan Results

Baseline raw reports are stored in [`docs/evidence/before-hardening/`](docs/evidence/before-hardening/) (CI run [`50514048277`](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/runs/50514048277)). Hardening changes and after-scan triage live in open [PR #36](https://github.com/mohameddhiaabidi3301/linkforge-devops/pull/36) (CI run [`50522146280`](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/runs/50522146280)).

| Scanner | Before (`50514048277`, `main`) | After (`50522146280`, PR #36) | Key Change |
|---|---:|---:|---|
| **Bandit** (`-r app -ll`) | `0` issues (`192` LOC) | **`0` issues (`230` LOC)** | Clean; `#nosec`: `0` |
| **pip-audit** (`requirements.txt`) | Not configured | **`0` known vulnerabilities** | Gate added in PR #36 |
| **Trivy image table** (`HIGH,CRITICAL`, `ignore-unfixed: true`) | `0` fixable | **`0` fixable** | Debian 12.15 + Python runtime clean |
| **Trivy SARIF** (CI artifact) | `5` MEDIUM + `1` LOW (`pip 25.0.1`) | **`0` findings** | Removed `pip` from runtime stage |
| **Trivy config** (`Dockerfile` + `k8s/`) | `0` (`Dockerfile` only) | **`0`** (`Dockerfile` + 10 K8s manifests) | Zero misconfigurations |
| **ZAP Baseline** | `0` Low, `1` Info (`10049` Storable) | **`FAIL-NEW: 0, WARN-NEW: 0, INFO: 1, PASS: 67`** | `fail_action: true` + `Cache-Control: no-store` |
| **ZAP API Scan** (`/openapi.json`, `ENABLE_DOCS=true` in CI only) | `2` Low (`10021`, `90004`), `3` Info | **`0` Low (`FAIL-NEW: 0, WARN-NEW: 0, PASS: 120`)** | Security-headers middleware + `fail_action: true` |

### Known Limitations
- **No authentication / authorization** on link creation or stats endpoints.
- **No rate limiting** (production requires an API gateway, Ingress limit annotations, or Redis token bucket).
- **Open-redirect & phishing risk** inherent to URL shorteners (no domain reputation lookup).
- **Redis without password or TLS** on the internal Compose/Kind network (production requires Redis ACLs, TLS, and Secrets).
- **NetworkPolicy not enforced** by stock Kind's `kindnet` CNI (requires Calico/Cilium).
- **Unfixed upstream OS CVEs:** a local unfiltered Trivy scan (`UNKNOWN..CRITICAL`, without `ignore-unfixed`) reported `383` unfixed Debian 12.15 findings (`will_not_fix` / `affected`), with `0` Python runtime package CVEs.

---

## Repository Structure

```text
.
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI routes, validation, atomic Redis storage
│   └── observability.py     # Prometheus metrics, JSON logging, OTel tracing
├── tests/
│   ├── conftest.py          # fakeredis + TestClient fixtures
│   ├── test_api.py          # Endpoints, validation, alias, TTL, metrics, logs
│   └── test_tracing.py      # trace_id correlation, traceparent, excluded paths
├── monitoring/
│   ├── prometheus.yml
│   └── grafana/
│       ├── provisioning/    # Auto-loaded datasource & dashboard provider
│       └── dashboards/linkforge.json
├── k8s/                     # Kustomize manifests + kind-config.yaml
├── scripts/
│   ├── generate_traffic.py  # Stdlib synthetic traffic generator
│   ├── smoke_test.sh        # E2E Kind smoke test (incl. 2-pod shared Redis)
│   ├── verify_api.py        # Live Redis API verification script
│   └── verify_observability.py
├── docs/
│   ├── architecture.md      # Runtime, CI/CD, and tracing Mermaid diagrams
│   ├── peer-review-guide.md # Constructive PR review guide (#17)
│   └── evidence/            # Scan reports & screenshot evidence
├── .github/
│   ├── workflows/ci.yml     # Test, SAST, Trivy, ZAP, Docker Hub publish
│   ├── workflows/cd.yml     # Ephemeral Kind deploy, smoke test, ZAP
│   ├── pull_request_template.md
│   └── ISSUE_TEMPLATE/task.md
├── .zap/rules.tsv           # Justified ZAP rule settings
├── Dockerfile               # Hardened multi-stage, non-root UID 10001
├── docker-compose.yml       # api, redis, jaeger, prometheus, grafana
├── .env.example
├── pyproject.toml           # Ruff configuration
├── pytest.ini
├── requirements.txt
└── requirements-dev.txt
```

---

## Troubleshooting

- **`/ready` returns `503`:** verify Redis is running (`docker compose ps` or `kubectl -n linkforge get pods`) and `REDIS_URL` matches the service host.
- **Kind `port 80/443/8080 already allocated`:** `k8s/kind-config.yaml` intentionally uses host ports `8880` and `8443` to avoid root permissions and local port conflicts.
- **Grafana asks for password / fails to start:** copy `.env.example` to `.env` and set `GRAFANA_ADMIN_PASSWORD`.
- **No traces in Jaeger:** ensure `OTEL_SDK_DISABLED=false`, `OTEL_EXPORTER_OTLP_ENDPOINT` points to `:4318`, and generate traffic to non-excluded routes (`/shorten`, `/{code}`, `/stats/{code}`) — wait ~5s for `BatchSpanProcessor` to flush.
- **HPA shows `<unknown>/70%` in Kind:** install `metrics-server` (not bundled in stock Kind).

---

## Lessons Learned

1. **Docker layer awareness matters:** BuildKit `--mount=type=bind` saved ~9 MB vs copying `/wheels`, and removing `pip` from the runtime stage eliminated all 6 Python-package CVEs reported in Trivy SARIF.
2. **Action flag verification saves debugging time:** `zaproxy/action-baseline` and `zaproxy/action-api-scan` needed explicit `cmd_options: -c .zap/rules.tsv` for the rules file to be honored inside the container.
3. **Observability pays off immediately:** correlating `trace_id` between single-line JSON pod logs and in-cluster Jaeger spans made verifying end-to-end Kubernetes behavior straightforward.
4. **Honest gating beats silenced warnings:** documenting optional Kind gaps (`metrics-server`, `ingress-nginx`, `kindnet`) and unfixed upstream Debian CVEs keeps security posture accurate and defensible.

## License

[MIT](LICENSE)
