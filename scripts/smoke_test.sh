#!/usr/bin/env bash
set -euo pipefail

NAMESPACE="${NAMESPACE:-linkforge}"
SERVICE="${SERVICE:-svc/linkforge}"
PORT_SVC="${PORT_SVC:-18000}"
PORT_POD1="${PORT_POD1:-18001}"
PORT_POD2="${PORT_POD2:-18002}"

PIDS=()
cleanup() {
  for pid in "${PIDS[@]:-}"; do
    if [[ -n "${pid}" ]] && kill -0 "${pid}" 2>/dev/null; then
      kill "${pid}" 2>/dev/null || true
      wait "${pid}" 2>/dev/null || true
    fi
  done
}
trap cleanup EXIT

wait_for_health() {
  local port="$1"
  for _ in $(seq 1 30); do
    if curl -fsS "http://127.0.0.1:${port}/health" >/dev/null 2>&1; then
      return 0
    fi
    sleep 0.5
  done
  echo "ERROR: port ${port} did not become healthy in time" >&2
  return 1
}

echo "==> Port-forwarding ${SERVICE} to localhost:${PORT_SVC}"
kubectl -n "${NAMESPACE}" port-forward "${SERVICE}" "${PORT_SVC}:8000" >/tmp/pf-svc.log 2>&1 &
PIDS+=("$!")
wait_for_health "${PORT_SVC}"

echo "==> Checking /health"
HEALTH="$(curl -fsS "http://127.0.0.1:${PORT_SVC}/health")"
echo "    /health -> ${HEALTH}"
echo "${HEALTH}" | grep -q '"status":"ok"'

echo "==> Checking /ready"
READY="$(curl -fsS "http://127.0.0.1:${PORT_SVC}/ready")"
echo "    /ready -> ${READY}"
echo "${READY}" | grep -q '"status":"ready"'

echo "==> Creating link via POST /shorten"
ALIAS="smoke-$(date +%s)-$$"
CREATE_RESP="$(curl -fsS -w '\n%{http_code}' -X POST "http://127.0.0.1:${PORT_SVC}/shorten" \
  -H 'Content-Type: application/json' \
  -d "{\"url\":\"https://example.com/smoke\",\"alias\":\"${ALIAS}\",\"ttl_seconds\":300}")"
CREATE_CODE="$(echo "${CREATE_RESP}" | tail -n1)"
CREATE_BODY="$(echo "${CREATE_RESP}" | sed '$d')"
echo "    POST /shorten -> ${CREATE_CODE} ${CREATE_BODY}"
test "${CREATE_CODE}" -eq 201

echo "==> Verifying GET /${ALIAS} returns 307 redirect"
REDIR_HEADERS="$(curl -sS -o /dev/null -D - "http://127.0.0.1:${PORT_SVC}/${ALIAS}")"
REDIR_STATUS="$(echo "${REDIR_HEADERS}" | awk 'NR==1{print $2}')"
REDIR_LOC="$(echo "${REDIR_HEADERS}" | awk 'tolower($1)=="location:"{gsub(/\r/,"",$2); print $2}')"
echo "    GET /${ALIAS} -> ${REDIR_STATUS} Location: ${REDIR_LOC}"
test "${REDIR_STATUS}" -eq 307
test "${REDIR_LOC}" = "https://example.com/smoke"

echo "==> Verifying GET /stats/${ALIAS} shows clicks == 1"
STATS="$(curl -fsS "http://127.0.0.1:${PORT_SVC}/stats/${ALIAS}")"
echo "    /stats/${ALIAS} -> ${STATS}"
CLICKS="$(echo "${STATS}" | python3 -c 'import json,sys; print(json.load(sys.stdin)["clicks"])')"
test "${CLICKS}" -eq 1

echo "==> Verifying /metrics exposes http_requests_total"
METRICS="$(curl -fsS "http://127.0.0.1:${PORT_SVC}/metrics")"
echo "${METRICS}" | grep -q '^http_requests_total{'
echo "    /metrics -> contains http_requests_total"

echo "==> Verifying shared Redis across two distinct pods"
mapfile -t PODS < <(kubectl -n "${NAMESPACE}" get pods -l app.kubernetes.io/name=linkforge --field-selector=status.phase=Running -o jsonpath='{range .items[*]}{.metadata.name}{"\n"}{end}')
if [[ "${#PODS[@]}" -lt 2 ]]; then
  echo "ERROR: expected at least 2 running linkforge pods, got ${#PODS[@]}" >&2
  exit 1
fi
POD1="${PODS[0]}"
POD2="${PODS[1]}"
echo "    Using pod1=${POD1} and pod2=${POD2}"

kubectl -n "${NAMESPACE}" port-forward "pod/${POD1}" "${PORT_POD1}:8000" >/tmp/pf-pod1.log 2>&1 &
PIDS+=("$!")
kubectl -n "${NAMESPACE}" port-forward "pod/${POD2}" "${PORT_POD2}:8000" >/tmp/pf-pod2.log 2>&1 &
PIDS+=("$!")
wait_for_health "${PORT_POD1}"
wait_for_health "${PORT_POD2}"

SHARED_ALIAS="shared-$(date +%s)-$$"
curl -fsS -X POST "http://127.0.0.1:${PORT_POD1}/shorten" \
  -H 'Content-Type: application/json' \
  -d "{\"url\":\"https://kubernetes.io\",\"alias\":\"${SHARED_ALIAS}\",\"ttl_seconds\":300}" >/dev/null
SHARED_STATUS="$(curl -sS -o /dev/null -w '%{http_code}' "http://127.0.0.1:${PORT_POD2}/${SHARED_ALIAS}")"
echo "    Created ${SHARED_ALIAS} on ${POD1}, read on ${POD2} -> HTTP ${SHARED_STATUS}"
test "${SHARED_STATUS}" -eq 307

echo "SUCCESS: All smoke tests passed!"
