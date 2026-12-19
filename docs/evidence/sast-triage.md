# SAST, Dependency & Container Scan Triage (Before vs After Phase 8)

- **Before baseline:** CI run [`50514048277`](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/runs/50514048277) (`main`, `816d31321bf7bd47d4ec94bd55f39207287fe2a5`, 2026-12-19) — raw files in `docs/evidence/before-hardening/`
- **After hardening:** CI run [`50522146280`](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/runs/50522146280) (`feature/14-security-hardening`, PR #36, 2026-12-19) — raw files in `docs/evidence/after-hardening/`

## Summary Counts

| Scanner | Scope | Before | After | Status |
|---|---|---:|---:|---|
| **Bandit** (`-r app -ll`) | Python SAST (`#nosec`: 0) | 0 issues (192 LOC) | **0 issues** (230 LOC) | Clean |
| **pip-audit** (`-r requirements.txt`) | Runtime dependency CVEs | Not configured | **0 known vulnerabilities** | Clean (gate added) |
| **Trivy image table** (`HIGH,CRITICAL`, `ignore-unfixed: true`) | Debian 12.15 + Python runtime | 0 fixable HIGH/CRITICAL | **0 fixable HIGH/CRITICAL** | Clean |
| **Trivy SARIF** (CI artifact) | Fixable CVEs surfaced in SARIF | **5 MEDIUM + 1 LOW** (`pip 25.0.1`) | **0 results** | Fixed |
| **Trivy config** (`Dockerfile` + `k8s/`) | IaC misconfigurations (`HIGH,CRITICAL`) | 0 (Dockerfile only) | **0** (Dockerfile + 10 K8s manifests) | Clean |
| **Trivy full local scan** (`UNKNOWN..CRITICAL`, no `ignore-unfixed`) | All OS + Python packages | Not run locally | **383 Debian 12.15** (`0` Python) | Accepted (unfixed upstream) |

## Finding-by-Finding Decisions

| Finding | Tool | Severity | Package / Target | Decision | Action / Justification |
|---|---|---|---|---|---|
| `CVE-2025-8869` | Trivy SARIF | MEDIUM | `pip 25.0.1` | **Fixed** | Removed `pip` from runtime image after installing wheels (`Dockerfile`), eliminating the package and its attack surface. Fixed version upstream was `25.3`. |
| `CVE-2026-13346` | Trivy SARIF | MEDIUM | `pip 25.0.1` | **Fixed** | Removed `pip` from runtime image. Fixed version upstream was `26.2.0`. |
| `CVE-2026-3219` | Trivy SARIF | MEDIUM | `pip 25.0.1` | **Fixed** | Removed `pip` from runtime image. Fixed version upstream was `26.1`. |
| `CVE-2026-6357` | Trivy SARIF | MEDIUM | `pip 25.0.1` | **Fixed** | Removed `pip` from runtime image. Fixed version upstream was `26.1`. |
| `CVE-2026-8643` | Trivy SARIF | MEDIUM | `pip 25.0.1` | **Fixed** | Removed `pip` from runtime image. Fixed version upstream was `26.1.2`. |
| `CVE-2026-1703` | Trivy SARIF | LOW | `pip 25.0.1` | **Fixed** | Removed `pip` from runtime image. Fixed version upstream was `26.0`. |
| Debian 12.15 OS packages (383 total: 11 UNKNOWN, 118 LOW, 175 MEDIUM, 77 HIGH, 2 CRITICAL) | Local full Trivy scan | Various | Base image `python:3.12.16-slim-bookworm` | **Accepted (upstream unfixed)** | All reported items in the local un-filtered scan carry `will_not_fix` or `affected` status in Debian bookworm; `apt-get upgrade -y` is already run during build. CI continues to fail on any *fixable* HIGH/CRITICAL vulnerability. |

## Supply Chain Controls Added
- `.github/dependabot.yml` enabled for weekly updates on `pip`, `docker`, and `github-actions`.
- `pip-audit==2.10.1` pinned in `requirements-dev.txt` and executed as a CI gate in the `sast` job.
