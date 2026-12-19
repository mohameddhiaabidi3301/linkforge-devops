# LinkForge — Live Demo Script (~4–5 minutes inside presentation)

Use this step-by-step script during the presentation. Have the Compose stack and Kind cluster **already running before presenting** so you spend demo time showing behavior, not pulling images.

---

## Pre-Presentation Setup (10 min before)

```bash
# 1. Start Docker Compose stack (for Grafana/Prometheus/Jaeger UI tabs)
cp -n .env.example .env
# Edit .env to set GRAFANA_ADMIN_PASSWORD
docker compose up -d --build
python3 scripts/generate_traffic.py --url http://127.0.0.1:8000 --rounds 12 --delay 0.1

# 2. Pre-open browser tabs:
#    - http://localhost:3000/d/linkforge-overview  (Grafana)
#    - http://localhost:9090/targets               (Prometheus)
#    - http://localhost:16686/search?service=linkforge (Jaeger)
#    - https://github.com/mohameddhiaabidi3301/linkforge-devops/actions
#    - https://hub.docker.com/r/dhia1958/linkforge/tags

# 3. Optional: start Kind cluster (run AFTER stopping Compose only if port 8000 conflicts)
kind create cluster --name linkforge --config k8s/kind-config.yaml
docker build -t linkforge:demo . && kind load docker-image linkforge:demo --name linkforge
kubectl apply -k k8s/
kubectl -n linkforge rollout status deploy/redis deploy/jaeger deploy/linkforge --timeout=180s
```

---

## Step 1 — Docker Compose & Observability (90 s)

**Commands**
```bash
docker compose ps
curl -sS http://localhost:8000/health
curl -sS http://localhost:8000/ready
curl -sS -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url":"https://kubernetes.io","alias":"live-demo","ttl_seconds":300}'
curl -sS -i http://localhost:8000/live-demo | head -n 5
curl -sS http://localhost:8000/stats/live-demo
```

**Expected output**
- All 5 services show `Up ... (healthy)`.
- `/health` → `{"status":"ok"}`; `/ready` → `{"status":"ready"}`.
- `POST /shorten` → `201 Created` with `"code":"live-demo"` and `expires_at`.
- `GET /live-demo` → `HTTP/1.1 307 Temporary Redirect`, `location: https://kubernetes.io`.
- `/stats/live-demo` → `"clicks":1`.

**Show in browser**
1. **Prometheus** (`/targets`): `linkforge` (`api:8000`) is **`UP`**.
2. **Grafana** (`/d/linkforge-overview`): 8 panels showing requests, status codes, error rate %, p50/p95/p99 latency.
3. **Logs + Jaeger correlation:**
   ```bash
   docker compose logs --no-log-prefix api --tail 5
   ```
   Copy `trace_id` from the `POST /shorten` JSON line → paste into **Jaeger** search → show `POST /shorten` + child span `redis.save_link`.

**Fallback if Compose fails:** Open archived real outputs:
- `docs/evidence/docker-compose-ps.txt`
- `docs/evidence/metrics-sample.txt`
- `docs/evidence/logs-sample.jsonl`

---

## Step 2 — Kubernetes (Kind) Multi-Replica, Shared Redis & Self-Healing (90 s)

**Commands**
```bash
kubectl -n linkforge get pods,svc,pdb -o wide

# Automated E2E smoke test (checks /health, /ready, 307, clicks==1, /metrics, AND 2-pod shared Redis)
bash scripts/smoke_test.sh

# Self-healing demo
POD=$(kubectl -n linkforge get pods -l app.kubernetes.io/name=linkforge -o jsonpath='{.items[0].metadata.name}')
kubectl -n linkforge delete pod "$POD"
kubectl -n linkforge get pods -l app.kubernetes.io/name=linkforge -w
```
*(Press `Ctrl+C` once the replacement pod shows `1/1 Running`.)*

**Expected output**
- 4 pods `1/1 Running` (`jaeger`, `redis`, and 2× `linkforge`).
- `smoke_test.sh` prints `Created shared-... on <pod1>, read on <pod2> -> HTTP 307` and `SUCCESS: All smoke tests passed!`.
- Deleted pod is immediately recreated by the ReplicaSet and reaches `1/1 Running` (~8 s).

**Bonus Rolling Update (if time allows, 30 s)**
```bash
kubectl -n linkforge set env deploy/linkforge DEMO_REV=v2
kubectl -n linkforge rollout status deploy/linkforge --timeout=120s
kubectl -n linkforge rollout history deploy/linkforge
```

**Fallback if Kind is slow or fails:** Open archived real outputs:
- `docs/evidence/k8s-get-pods.txt`
- `docs/evidence/smoke-test.txt`
- `docs/evidence/k8s-self-healing.txt`
- `docs/evidence/k8s-rolling-update.txt`

---

## Step 3 — CI/CD & Security Evidence in Browser (60 s)

1. Open GitHub Actions **CI run `50519416199`** (5 green jobs incl. `Publish to Docker Hub`) and **CD run `50521137201`** (ephemeral Kind + smoke test + ZAP).
2. Open **Docker Hub** tags (`dhia1958/linkforge`): point out `latest` + full commit-SHA tags (`53.86 MB` compressed).
3. Open **PR #36** (Phase 8 security hardening): highlight before → after table (`6 → 0` Trivy SARIF findings on `pip`, `2 → 0` Low ZAP API findings, `fail_action: true`).

**Fallback if Wi-Fi drops:** Open local copies:
- `docs/evidence/before-hardening/SUMMARY.md`
- `docs/evidence/dockerhub-tags.txt`
- `docs/evidence/bandit-output.txt`
- `docs/report/report.pdf` (page 2 table)

---

## Cleanup After Presentation

```bash
docker compose down
kind delete cluster --name linkforge
```
