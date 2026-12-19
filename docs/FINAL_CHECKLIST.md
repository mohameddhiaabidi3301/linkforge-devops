# LinkForge — Final Submission Checklist & Rubric Mapping

This checklist maps **every professor objective, deliverable, and rubric line** to the exact file or URL that proves it, and lists the remaining manual actions.

- **Repository:** https://github.com/mohameddhiaabidi3301/linkforge-devops
- **Docker Hub:** https://hub.docker.com/r/dhia1958/linkforge/tags
- **Project Board:** https://github.com/users/mohameddhiaabidi3301/projects/1

---

## 1. Official Objectives Mapping

| # | Objective | Evidence (File / URL) | Status |
|---|---|---|---|
| 1 | GitHub Issues / Projects to break work down | Issues `#1`–`#17` & `#26` on [Project Board](https://github.com/users/mohameddhiaabidi3301/projects/1) (`Todo / In progress / In review / Done`) | ✅ Done |
| 2 | Small backend service / REST API | `app/main.py`, `app/observability.py` (`TODO-LINECOUNT` pending `#26` refactor); `tests/` (34 tests, `99.49%` cov) | ✅ Done (slimming `#26` pending) |
| 3 | Git / GitHub version control | Public repo, Conventional Commits, branch protection (`main`), `.gitignore`, `LICENSE` (MIT) | ✅ Done |
| 4 | Dedicated PR per task + peer review exchange | PRs `#18`–`#38`; `docs/peer-review-guide.md`; PR `#36` open for classmate review (`#17`) | ⏳ Peer review screenshots pending |
| 5 | CI/CD pipeline (GitHub Actions) | `.github/workflows/ci.yml` ([CI `50519416199`](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/runs/50519416199)), `.github/workflows/cd.yml` ([CD `50521137201`](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/runs/50521137201)) | ✅ Done |
| 6a | Observability — Metrics | `app/observability.py`, `monitoring/prometheus.yml`, `monitoring/grafana/`, `docs/evidence/metrics-sample.txt` | ✅ Done (UI screenshots pending) |
| 6b | Observability — Structured logs | JSON stdout logs with `trace_id`/`span_id`; `docs/evidence/logs-sample.jsonl` | ✅ Done |
| 6c | Observability — Tracing | OTel → Jaeger in Compose & Kind; `tests/test_tracing.py` | ✅ Done (UI screenshot pending) |
| 7 | Security checks (SAST + DAST) | Bandit + `pip-audit` + Trivy + OWASP ZAP; `docs/evidence/before-hardening/`; PR `#36` (`after-hardening/`, triage docs) | ✅ Done (merge `#36` pending) |
| 8 | Containerize with Docker | `Dockerfile` (multi-stage, non-root `10001`), `docker-compose.yml`, `.env.example`, `docs/evidence/docker-compose-ps.txt` | ✅ Done |
| 9 | Deploy & run in Kubernetes (Kind) | `k8s/` (Kustomize, 2 replicas, Redis, Jaeger, optional extras), `docs/evidence/k8s-*.txt`, `docs/evidence/smoke-test.txt` | ✅ Done |
| 10 | Documentation (`README.md`) | `README.md` (bash + PowerShell, badges, Mermaid, security table, limits) & `docs/architecture.md` | ✅ Done (`TODO-LINECOUNT` pending) |
| 11 | Final report (1–2 pages) | `docs/report/report.docx` & `docs/report/report.pdf` (verified **2 pages, A4**) | ✅ Done (`TODO-LINECOUNT` pending) |

---

## 2. Official Deliverables Mapping

| # | Deliverable | Proof | Status |
|---|---|---|---|
| 1 | GitHub repo w/ source, Dockerfile, K8s manifests | https://github.com/mohameddhiaabidi3301/linkforge-devops | ✅ |
| 2 | CI/CD pipeline (build, test, scan, deploy) | `.github/workflows/ci.yml` + `cd.yml` (runs `50519416199`, `50521137201`) | ✅ |
| 3 | Published Docker image (Docker Hub) | `dhia1958/linkforge:latest` & SHA tags (`53.86 MB` compressed) — `docs/evidence/dockerhub-tags.txt` | ✅ |
| 4 | Service deployed & accessible locally | Compose (`:8000`) & Kind (`kubectl port-forward svc/linkforge 8000:8000`) | ✅ |
| 5 | Evidence of observability | `metrics-sample.txt`, `logs-sample.jsonl`, Jaeger trace IDs (`d60fb5990599d964d9c4523cea3f62be`) | ⏳ Screenshots pending |
| 6 | Evidence of security scans (SAST + DAST) | `docs/evidence/before-hardening/`, `bandit-output.txt`; `after-hardening/` + triage on open PR `#36` | ⏳ Merge `#36` pending |
| 7 | Final report + presentation (~10 min) + Q&A | `docs/report/report.pdf`, `docs/report/report.docx`, `docs/report/presentation.pptx`, `docs/demo-script.md`, `docs/qa-prep.md` | ✅ |

---

## 3. Grading Rubric Readiness

| Rubric Line | Weight | Key Evidence |
|---|---:|---|
| Backend functionality | 10% | FastAPI + Redis + alias + TTL + SSRF prevention; 34 tests (`99.49%` cov); Issue `#26` pending for slimming |
| GitHub workflow | 10% | Project board, Issues `#1`–`#17` & `#26`, PRs `#18`–`#38`, branch protection, `peer-review-guide.md` |
| CI/CD pipeline | 15% | SHA-pinned `ci.yml` + `cd.yml`, Buildx cache, Docker Hub publish w/ SBOM, ephemeral Kind smoke test + ZAP |
| Containerization | 10% | Multi-stage `Dockerfile` (non-root `10001`, runtime `pip` removed in `#36`), 5-service Compose stack |
| Observability | 15% | Prometheus route-template metrics, 8-panel Grafana auto-provisioned, JSON logs w/ `trace_id`, OTel → Jaeger in Kind |
| Security (SAST + DAST) | 10% | Bandit (`0`), `pip-audit` (`0`), Trivy SARIF (`6 → 0`), Trivy config (`0`), ZAP (`2 Low → 0`, `fail_action: true` in `#36`) |
| Kubernetes deployment | 10% | Kustomize `k8s/`, hardened `securityContext`, 2-pod shared Redis, self-healing (`8 s`), rolling update Rev `1 → 3` |
| Final report, presentation, Q&A | 20% | 2-page A4 report (DOCX/PDF), 12-slide PPTX w/ ~50s notes, `demo-script.md`, 32-question `qa-prep.md` |

---

## 4. Manual Actions Still Pending (Your Checklist)

1. **Peer review exchange (Issue `#17`):**
   - Ask a classmate to review open **[PR #36](https://github.com/mohameddhiaabidi3301/linkforge-devops/pull/36)** (security hardening).
   - Review one of your classmate's PRs using `docs/peer-review-guide.md`.
   - Save screenshots in `docs/evidence/peer-review/my-pr-review.png` and `classmate-pr-review.png`.
2. **Merge PR `#36` (`#14`):** Once reviewed, approve merging PR `#36` so `after-hardening/`, `sast-triage.md`, `dast-triage.md`, runtime `pip` removal, security headers, Dependabot, `pip-audit`, and `fail_action: true` land on `main` (and verify its post-merge CI + CD runs).
3. **Slimming refactor (Issue `#26`) & replace `TODO-LINECOUNT`:** After `#36` merges, run the `#26` slimming refactor and replace `TODO-LINECOUNT` in `README.md`, `docs/report/report.docx`/`report.pdf`, and `presentation.pptx` (then close `#16` and `#26`).
4. **Capture browser screenshots (save under `docs/evidence/`):**
   - Start Compose briefly (`docker compose up -d --build && python3 scripts/generate_traffic.py --url http://127.0.0.1:8000 --rounds 12 --delay 0.1`):
     - `prometheus-targets.png` — http://localhost:9090/targets
     - `prometheus-query.png` — http://localhost:9090/graph
     - `grafana-dashboard.png` — http://localhost:3000/d/linkforge-overview
     - `jaeger-trace.png` — http://localhost:16686/search?service=linkforge
   - GitHub / Docker Hub:
     - `dockerhub-tags.png` — https://hub.docker.com/r/dhia1958/linkforge/tags
     - `github-project-board.png` — https://github.com/users/mohameddhiaabidi3301/projects/1 *(toggle board visibility to Public in Settings if professor needs link access)*
     - `github-issues.png` — https://github.com/mohameddhiaabidi3301/linkforge-devops/issues?q=is%3Aissue
     - `github-prs.png` — https://github.com/mohameddhiaabidi3301/linkforge-devops/pulls?q=is%3Apr
     - `ci-run-green.png` — https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/runs/50519416199
     - `cd-run-green.png` — https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/runs/50521137201
5. **Rehearse the 10-minute presentation** using `docs/report/presentation.pptx` speaker notes and `docs/demo-script.md`.
