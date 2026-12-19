# DAST (OWASP ZAP) Triage (Before vs After Phase 8)

- **Before baseline:** CI run [`50514048277`](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/runs/50514048277) (`main`, `816d31321bf7bd47d4ec94bd55f39207287fe2a5`, 2026-12-19, `fail_action: false`) — raw files in `docs/evidence/before-hardening/`
- **After hardening:** CI run [`50522146280`](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/runs/50522146280) (`feature/14-security-hardening`, PR #36, 2026-12-19, **`fail_action: true`** with `-c .zap/rules.tsv`) — raw files in `docs/evidence/after-hardening/`

## Summary Counts (`report_json.json`)

| Scan | Risk Level | Before | After | Delta |
|---|---|---:|---:|---|
| **ZAP Baseline** (`http://127.0.0.1:8000`) | High | 0 | **0** | 0 |
| **ZAP Baseline** | Medium | 0 | **0** | 0 |
| **ZAP Baseline** | Low | 0 | **0** | 0 |
| **ZAP Baseline** | Informational | 1 | **1** | Alert changed (cacheable → `no-store`) |
| **ZAP API Scan** (`/openapi.json`, `ENABLE_DOCS=true` in CI only) | High | 0 | **0** | 0 |
| **ZAP API Scan** | Medium | 0 | **0** | 0 |
| **ZAP API Scan** | Low | **2** | **0** | **-2 (100% resolved)** |
| **ZAP API Scan** | Informational | 3 | **3** | Expected probes / `no-store` |

### Console Gate Summary (Run `50522146280`, `fail_action: true`)
```text
ZAP Baseline Scan: FAIL-NEW: 0  FAIL-INPROG: 0  WARN-NEW: 0  WARN-INPROG: 0  INFO: 1  IGNORE: 0  PASS: 67
ZAP API Scan:      FAIL-NEW: 0  FAIL-INPROG: 0  WARN-NEW: 0  WARN-INPROG: 0  INFO: 0  IGNORE: 0  PASS: 120
```

## Finding-by-Finding Decisions

| Plugin ID | Alert Name | Risk | Scan(s) | Before → After (instances) | Decision | Action / Justification |
|---|---|---|---|---|---|---|
| `10021` | X-Content-Type-Options Header Missing | Low | API | `4` → **`0`** | **Fixed** | Added `X-Content-Type-Options: nosniff` in `SECURITY_HEADERS` middleware (`app/observability.py`). |
| `90004` | Cross-Origin-Resource-Policy Header Missing or Invalid | Low | API | `4` → **`0`** | **Fixed** | Added `Cross-Origin-Resource-Policy: same-origin` (plus `COOP: same-origin`, `CSP`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy`). |
| `10049` | Storable and Cacheable Content | Informational | Baseline, API | `2` / `5` → **`0`** | **Fixed** | Added `Cache-Control: no-store` to API responses to prevent caching in shared proxies. |
| `10049` | Non-Storable Content | Informational | Baseline, API | `0` / `1` → `1` / `5` | **Accepted (`INFO` in `.zap/rules.tsv`)** | Expected consequence of setting `Cache-Control: no-store` deliberately. Classified as `INFO` so `fail_action: true` does not fail on our own hardening header. |
| `100000` | A Client Error response code was returned by the server | Informational | API | `20` → `129` | **Accepted (`INFO` in `.zap/rules.tsv`)** | Expected when ZAP fuzzes missing codes and invalid payloads against FastAPI/Pydantic validation (`404`/`422`). Server errors (`5xx`) remain gated by rule `90022`. |
| `10104` | User Agent Fuzzer | Informational | API | `0` → `5` | **Informational (default)** | Informational notice from ZAP's OpenAPI scan testing responses across User-Agent strings; zero security impact reported. |

## `.zap/rules.tsv` Integrity Note
No Low, Medium, or High security-header or vulnerability rule (`10021`, `90004`, `10038` CSP, `10020` X-Frame-Options, `90022` Application Error Disclosure) is ignored. Only `INFO` entries for intentional `no-store` (`10049`) and expected `4xx` probes (`100000`), plus Swagger/timestamp informational rules (`10027`, `10096`), are configured. Passing `-c .zap/rules.tsv` via `cmd_options` was required so the ZAP container actually loaded the rules file.

## Remaining Limitations (Out of Scope for University Demo)
- No authentication/authorization on `/shorten` or `/stats/{code}`.
- No rate limiting (would require API gateway, Ingress annotations, or Redis token bucket).
- Inherent open-redirect / phishing risk of URL shorteners (no domain reputation lookup).
- Redis runs without authentication or TLS on the internal cluster/Compose network.
- Kubernetes `NetworkPolicy` manifests are accepted but not enforced by stock Kind's `kindnet` CNI.
