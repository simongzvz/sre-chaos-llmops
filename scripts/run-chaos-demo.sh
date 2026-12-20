#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${1:-http://localhost:8000}"

echo "1. Health-Check:"
curl -sS "${BASE_URL}/health" && echo ""

echo "2. Fault Injection (error_rate=0.5, latency_ms=250):"
curl -sS -X POST "${BASE_URL}/chaos/configure" \
  -H "Content-Type: application/json" \
  -d '{"error_rate": 0.5, "latency_ms": 250}' && echo ""

echo "3. Test-Requests (erwartet teils 200, teils 500):"
for i in $(seq 1 6); do
  code=$(curl -s -o /dev/null -w "%{http_code}" "${BASE_URL}/")
  echo "Request $i -> HTTP $code"
done

echo "4. LLMOps Incident-Analyse abrufen:"
curl -sS -X POST "${BASE_URL}/analyze" \
  -H "Content-Type: application/json" \
  -d '{"alert_name":"ChaosApiHighErrorRate","namespace":"chaos-lab","summary":"Injected 5xx and latency spike"}' && echo ""

echo "5. Chaos zurücksetzen:"
curl -sS -X POST "${BASE_URL}/chaos/reset" && echo ""
