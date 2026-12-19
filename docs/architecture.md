# LinkForge Architecture

This document illustrates both the **runtime architecture** (Docker Compose and Kubernetes/Kind) and the **CI/CD pipeline flow** for `linkforge-devops`.

## 1. Runtime Architecture (Kubernetes / Kind & Docker Compose)

```mermaid
flowchart LR
    Client["Client / curl / PowerShell"] -->|"HTTP :8000 (port-forward)<br/>or :8880/:8443 (Ingress hostPorts)"| Ingress["Service / Ingress<br/>linkforge:8000"]

    subgraph NS["Namespace: linkforge (or Compose network)"]
        Ingress --> Pod1["LinkForge API Pod 1<br/>FastAPI + Uvicorn<br/>UID 10001 (non-root)"]
        Ingress --> Pod2["LinkForge API Pod 2<br/>FastAPI + Uvicorn<br/>UID 10001 (non-root)"]

        Pod1 -->|"HSET / SET NX / INCR / EXPIRE<br/>TCP :6379"| Redis[("Redis 7.4<br/>Shared Link & Click Store")]
        Pod2 -->|"HSET / SET NX / INCR / EXPIRE<br/>TCP :6379"| Redis

        Pod1 -.->|"OTLP HTTP /v1/traces<br/>TCP :4318"| Jaeger["Jaeger All-in-One 1.76<br/>UI :16686"]
        Pod2 -.->|"OTLP HTTP /v1/traces<br/>TCP :4318"| Jaeger

        Prom["Prometheus v3.17<br/>(Compose :9090)"] -->|"Scrape /metrics every 5s"| Pod1
        Prom -->|"Scrape /metrics every 5s"| Pod2
        Grafana["Grafana 13.4<br/>(Compose :3000)"] -->|"PromQL datasource"| Prom
    end

    Pod1 -.->|"JSON stdout logs<br/>(with trace_id / span_id)"| Logs["Container stdout / kubectl logs"]
    Pod2 -.->|"JSON stdout logs<br/>(with trace_id / span_id)"| Logs
```

### Key Runtime Design Decisions
- **Stateless API replicas + shared Redis:** Any pod can serve a link created by any other pod because both `link:{code}` hashes and atomic `clicks:{code}` counters live in Redis with synchronized TTL (`EXPIRE`).
- **SSRF prevention:** The service validates URL scheme (`http`/`https`), host, and length (`<= 2048`), and **never** fetches target URLs server-side.
- **In-cluster tracing:** Jaeger runs inside both Docker Compose and Kubernetes/Kind, so distributed traces (`service.name=linkforge`, custom `redis.*` child spans) work in both environments.
- **Low-cardinality metrics:** Prometheus `path` labels always use the FastAPI route template (`/{code}`, `/stats/{code}`, `/shorten`, `unmatched`), never raw short codes.
- **Hardened runtime:** Multi-stage Docker image, non-root UID/GID `10001`, `readOnlyRootFilesystem: true` (with `emptyDir /tmp`), `capabilities.drop: [ALL]`, `seccompProfile: RuntimeDefault`, `ENABLE_DOCS=false` by default, and `--no-access-log` on Uvicorn.

## 2. CI/CD Pipeline Flow (GitHub Actions)

```mermaid
flowchart TD
    Trigger["Push to main / Pull Request"] --> Test["Job 1: Lint & Test<br/>Ruff check + format<br/>pytest --cov=app >= 85%"]
    Trigger --> SAST["Job 2: SAST<br/>Bandit -r app -ll (Medium+)<br/>pip-audit (PR #36)"]

    Test --> Docker["Job 3: Build & Trivy Scan<br/>Buildx + GHA cache<br/>Trivy image (fail fixable HIGH/CRITICAL)<br/>Trivy config (Dockerfile + k8s/)"]

    Docker --> DAST["Job 4: DAST (OWASP ZAP)<br/>Ephemeral Redis + API<br/>(ENABLE_DOCS=true in CI only)<br/>ZAP Baseline + API Scan (/openapi.json)"]

    Test --> Publish
    SAST --> Publish
    Docker --> Publish
    DAST --> Publish

    Publish["Job 5: Publish (main push only)<br/>Docker Hub: dhia1958/linkforge:<sha> & :latest<br/>Provenance + SBOM attestations"]

    Publish -->|"workflow_run (success on main)<br/>or workflow_dispatch"| CD["CD Workflow: Ephemeral Kind<br/>1. helm/kind-action (k8s/kind-config.yaml)<br/>2. Build commit image & kind load<br/>3. kustomize edit set image + kubectl apply -k<br/>4. scripts/smoke_test.sh (2-pod shared Redis)<br/>5. Ephemeral ENABLE_DOCS=true + ZAP API Scan<br/>6. Upload artifacts + always delete cluster"]
```

## 3. Request Tracing & Log Correlation

```mermaid
sequenceDiagram
    participant C as Client
    participant F as FastAPIInstrumentor
    participant M as Observability Middleware
    participant R as Redis (redis_span)
    participant J as Jaeger (:4318)

    C->>F: POST /shorten (optional traceparent header)
    F->>M: Active span context (trace_id, span_id)
    M->>R: redis.save_link (child span)
    R-->>M: SET NX + HSET + EXPIRE ok
    M-->>C: 201 Created {code, short_path, expires_at}
    M-)Logs: Single-line JSON log with matching trace_id & span_id
    F-)J: Export spans via OTLP/HTTP (BatchSpanProcessor)
```
