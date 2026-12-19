# Security Scan Baseline (Before Phase 8 Hardening)

- **CI Run:** [`50514048277`](https://github.com/mohameddhiaabidi3301/linkforge-devops/actions/runs/50514048277) (`main`, commit `816d31321bf7bd47d4ec94bd55f39207287fe2a5`, 2026-12-19)
- **Docker Hub Publish:** Verified active tags on `dhia1958/linkforge`: `latest` and `816d31321bf7bd47d4ec94bd55f39207287fe2a5`

## Bandit (SAST — `bandit -r app -ll`)
- **Lines of code scanned:** `192` (`#nosec` skipped: `0`)
- **Issues:** `0` High, `0` Medium, `0` Low, `0` Undefined

## Trivy (Container Image Scan — `ignore-unfixed: true`)
- **Table (`HIGH,CRITICAL`):** `0` fixable HIGH/CRITICAL vulnerabilities across Debian 12.15 and all 16 Python runtime packages
- **SARIF (all severities surfaced in `trivy-results.sarif`):** `5` MEDIUM (`warning`) + `1` LOW (`note`), all in bundled `pip 25.0.1` (`CVE-2025-8869`, `CVE-2026-13346`, `CVE-2026-3219`, `CVE-2026-6357`, `CVE-2026-8643`, `CVE-2026-1703`; fixed in `pip >= 26.2.0`)

## OWASP ZAP Baseline (`http://127.0.0.1:8000`)
- **High:** 0 | **Medium:** 0 | **Low:** 0 | **Informational:** 1
  - `[Informational]` `10049` (count 2) — Storable and Cacheable Content

## OWASP ZAP API Scan (`http://127.0.0.1:8000/openapi.json`, `ENABLE_DOCS=true` in CI only)
- **High:** 0 | **Medium:** 0 | **Low:** 2 | **Informational:** 3
  - `[Low]` `10021` (count 4) — X-Content-Type-Options Header Missing
  - `[Low]` `90004` (count 4) — Cross-Origin-Resource-Policy Header Missing or Invalid
  - `[Informational]` `100000` (count 20) — A Client Error response code was returned by the server
  - `[Informational]` `10049` (count 5) — Storable and Cacheable Content
  - `[Informational]` `10049` (count 1) — Non-Storable Content
