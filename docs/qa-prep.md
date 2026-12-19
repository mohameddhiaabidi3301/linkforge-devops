# LinkForge — Professor Q&A Prep (32 Questions & Concise Answers)

---

### Backend & HTTP Design

**1. Why return HTTP `307 Temporary Redirect` instead of `301 Moved Permanently`?**
`301` is aggressively cached forever by browsers, so subsequent clicks bypass the API — breaking both atomic click counting (`INCR`) and TTL expiry. `307` preserves the HTTP method and tells clients to ask LinkForge each time.

**2. Why must `GET /{code}` be registered LAST in FastAPI?**
FastAPI matches routes in registration order. If `/{code}` were declared before `/health`, `/ready`, `/metrics`, or `/stats/{code}`, requests to `/health` would be captured as `code="health"` and return `404`.

**3. Why use Redis instead of an in-memory Python dictionary?**
An in-memory dict lives inside a single process. With 2+ Kubernetes replicas, a link created on Pod 1 would return `404` on Pod 2, and restarting a pod would wipe all links. Redis gives shared, atomic state across every replica.

**4. How do you prevent race conditions when generating short codes or custom aliases?**
LinkForge claims the code atomically with Redis `SET clicks:{code} 0 NX [EX ttl]`. Only one writer can win `NX`; custom aliases return `409 Conflict` if already taken, and random codes (`secrets.token_urlsafe(5)`) retry up to 5 times. If the subsequent `HSET` pipeline fails, `clicks:{code}` is deleted to roll back.

**5. How does TTL expiry work without orphaned keys?**
Both `clicks:{code}` (via `SET ... EX ttl`) and `link:{code}` (via `EXPIRE` in the same pipeline) receive the exact same TTL (`60` s to `30` days), so Redis evicts both together automatically.

**6. How does LinkForge avoid SSRF vulnerabilities?**
It never fetches, resolves, or previews the target URL server-side. It only validates syntax (`http`/`https`, non-empty host, `<= 2048` chars) via Pydantic.

**7. Why disable `/docs` and `/openapi.json` by default?**
In hardened runtime mode (`ENABLE_DOCS=false`), exposing interactive Swagger UI widens the attack surface and leaks API schema details. We enable it **only** inside ephemeral CI/CD ZAP jobs so ZAP can discover endpoints for its OpenAPI scan.

**8. Why keep `app/main.py` minimal and split `app/observability.py`?**
Separation of concerns keeps business logic easy to review, test, and audit while isolating cross-cutting concerns (metrics, JSON logging, tracing, security headers) in one reusable module.

---

### Observability (Metrics, Logs, Tracing)

**9. What are the three pillars of observability and how did you implement them?**
Metrics (Prometheus client scraping `/metrics` every 5 s → Grafana 8-panel dashboard), structured logs (single-line UTC JSON on stdout with `trace_id`/`span_id`), and distributed tracing (OpenTelemetry SDK exporting OTLP/HTTP spans to Jaeger, incl. custom `redis.*` child spans).

**10. Why use route templates in Prometheus labels instead of raw URLs?**
Raw URLs (e.g., `/abc123`, `/missing-999`) create **unbounded cardinality**: every unique short code allocates a new time series in Prometheus memory, eventually causing OOM crashes. Using FastAPI route templates (`/{code}`, `/stats/{code}`, `/shorten`, `unmatched`) keeps cardinality small and fixed.

**11. What is cardinality in Prometheus?**
Cardinality is the number of unique label-value combinations for a metric. Every unique combination creates a separate time series stored in RAM and disk TSDB.

**12. Why run Uvicorn with `--no-access-log`?**
Our middleware already emits structured JSON logs with route templates, latency, status, client IP, and `trace_id`. Disabling Uvicorn's plain-text access log avoids duplicate, unparsed log lines.

**13. Why exclude `/health`, `/ready`, and `/metrics` from logs and traces?**
Probes and scrapes fire every few seconds automatically. Including them drowns real user traffic in noise, wastes storage, and inflates span counts in Jaeger.

**14. How does distributed tracing propagate across services (`traceparent`)?**
OpenTelemetry honors the W3C Trace Context standard header `traceparent: 00-<trace_id>-<parent_span_id>-01`. `FastAPIInstrumentor` extracts that header, creates a child server span sharing the same `trace_id`, and `redis_span()` attaches child DB spans underneath it.

**15. How do you correlate a log line with a Jaeger trace?**
While a request executes inside the active span, `_trace_fields()` reads `trace.get_current_span().get_span_context()` and writes `trace_id` and `span_id` into the JSON log line — so you can paste `trace_id` straight into Jaeger's UI.

**16. Why use OTLP/HTTP instead of OTLP/gRPC?**
`opentelemetry-exporter-otlp-proto-http` avoids bundling the heavy native `grpcio` library, keeping the container image smaller, faster to build, and with a smaller attack surface.

**17. What are SLIs and SLOs, and which would you define for LinkForge?**
An **SLI** is a measurable indicator (e.g., availability = non-5xx ratio, latency = p95 duration of `GET /{code}`). An **SLO** is the target (e.g., 99.9% availability and p95 `< 50 ms` over 30 days), which drives error-budget alerts in Alertmanager.

---

### Containers & Kubernetes

**18. Why use a multi-stage Dockerfile?**
Build tools stay only in the `builder` stage (`pip wheel`). The `runtime` stage installs wheels via BuildKit `--mount=type=bind`, yielding a cleaner, smaller image (~53.86 MB compressed, ~240 MB unpacked) with fewer binaries for attackers.

**19. Why run as non-root UID `10001`?**
If a vulnerability ever grants code execution inside the container, running as an unprivileged user without a login shell prevents root-level tampering and complements Kubernetes Pod Security Standards (`restricted`).

**20. Why was `pip` removed from the runtime Docker image?**
Trivy SARIF flagged **5 MEDIUM + 1 LOW CVEs** inside the base image's bundled `pip 25.0.1`. Because a running FastAPI service never installs packages at runtime, deleting `pip` after wheel installation eliminated all 6 CVEs and shrank the attack surface.

**21. What is the difference between `startupProbe`, `readinessProbe`, and `livenessProbe`?**
- **`startupProbe`** (`/health`): gives slow containers extra time to boot before liveness checks start killing them.
- **`readinessProbe`** (`/ready`, pings Redis): removes a pod from Service endpoints if Redis is unreachable, without restarting it.
- **`livenessProbe`** (`/health`, no Redis): restarts the container only if the API process itself is deadlocked.

**22. What happens when a pod dies in Kubernetes?**
The Deployment's ReplicaSet detects that ready replicas dropped from `2` to `1`, immediately schedules a replacement pod, pulls/starts the container, waits for probes, and re-adds it to the Service — verified in `k8s-self-healing.txt` (~8 s recovery).

**23. What does `RollingUpdate` with `maxUnavailable: 0, maxSurge: 1` guarantee?**
Zero downtime: Kubernetes starts 1 new pod, waits until its `/ready` probe passes, and only then terminates 1 old pod — keeping at least 2 healthy replicas serving traffic throughout.

**24. What is Kustomize?**
A built-in `kubectl` tool (`kubectl apply -k`) that composes and patches YAML manifests cleanly without templates or Helm charts. Our CD pipeline uses `kustomize edit set image` in a temporary copy to deploy the exact commit image into Kind.

**25. Why did `HPA`, `Ingress`, and `NetworkPolicy` not enforce features on stock Kind?**
Stock Kind lacks three add-ons: `HPA` needs **`metrics-server`** (shows `<unknown>/70%`), `Ingress` needs an **`ingress-nginx`** controller (`ADDRESS` is empty), and `NetworkPolicy` needs an enforcing CNI like **Calico/Cilium** (Kind's default `kindnet` accepts objects without enforcing rules). We document them as optional honestly rather than pretending they enforce.

---

### CI/CD & Security

**26. What is the difference between SAST, SCA, container scanning, and DAST?**
- **SAST (Bandit):** scans source code statically without running it (e.g., unsafe `eval`, hardcoded passwords, SQLi patterns).
- **SCA (`pip-audit`):** checks dependency versions against known CVE databases.
- **Container/IaC scan (Trivy):** inspects OS packages, installed Python libraries, `Dockerfile`, and `k8s/` manifests for CVEs and misconfigurations.
- **DAST (OWASP ZAP):** attacks the running HTTP API over the network to test real headers, responses, and endpoints.

**27. What about the 383 unfixed Debian 12.15 CVEs from the local unfiltered Trivy scan?**
They all belong to upstream Debian bookworm OS packages flagged `will_not_fix` or `affected` (no vendor patch exists yet), with **`0` Python runtime package CVEs**. We already run `apt-get upgrade -y` during build and fail CI on any *fixable* HIGH/CRITICAL vulnerability (`ignore-unfixed: true`). In production, migrating to a minimal **distroless**, **Chainguard**, or **Alpine** base image dramatically reduces OS package count and noise.

**28. Why pin Python deps, Docker base tags, and GitHub Action commit SHAs?**
Mutable tags like `latest` or `@v4` can change upstream without notice, causing flaky builds or supply-chain attacks (tag hijacking). Pinning versions and full 40-char SHAs guarantees reproducible builds, paired with Dependabot for controlled weekly updates.

**29. How does the pipeline gate deployments?**
Branch protection on `main` requires a PR plus 4 passing checks (`Lint & Test`, `SAST`, `Build & Trivy`, `DAST`). `Publish` runs only on pushes to `main` after all 4 pass. `CD` runs via `workflow_run` only after `CI` succeeds, then executes `smoke_test.sh` and ZAP against the ephemeral Kind deployment.

**30. Why did you add `cmd_options: -c .zap/rules.tsv` to ZAP actions?**
During Phase 8, `fail_action: true` caught plugin `10049` (*Non-Storable Content*, caused by our own `Cache-Control: no-store`). Inspecting the CI logs revealed `zaproxy/action-baseline` didn't pass `rules_file_name` into the container's CLI command. Adding `cmd_options: -c .zap/rules.tsv` ensured ZAP honored our justified `INFO` rules without silencing any Low/Med/High rule.

**31. What does `docs/evidence/before-hardening/` vs `after-hardening/` prove?**
Measured improvement from real CI runs: Trivy SARIF went from **5 MEDIUM + 1 LOW (`pip 25.0.1`) → `0`**, ZAP API Scan went from **2 Low (`10021`, `90004`) → `0` Low (`PASS: 120`)**, `pip-audit` gate added (`0` vulns), and `fail_action: true` enabled in both CI and CD.

**32. What would you add first to take LinkForge to production?**
Authentication/API keys and rate limiting (API gateway/Ingress), TLS + managed Redis with ACLs/auth and persistent backups, enforcing CNI (Calico/Cilium), distroless/Chainguard base image, SLO-based Alertmanager alerts, centralized logging (Loki/ELK), and a real domain-reputation check to mitigate phishing redirects.
