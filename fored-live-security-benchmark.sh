#!/usr/bin/env bash
# Live 10-Second Security, TLS, Headers & SEO Benchmark via https://fored.id/audit
# Usage: ./fored-live-security-benchmark.sh https://fored.id https://example.com https://httpbin.org
# Full 17-point instant report (<60s via Monobank 299 UAH / ~$6.60) or Base USDC x402:
#   https://fored.id/audit  |  https://x402.fored.id/
set -euo pipefail

DOMAINS=("$@")
if [ ${#DOMAINS[@]} -eq 0 ]; then
  DOMAINS=("https://fored.id" "https://example.com" "https://httpbin.org" "https://news.ycombinator.com")
fi

echo "| Domain | Score | Grade | Checks | TTFB | TLS | Top Issue |"
echo "|---|---:|---|---:|---:|---|---|"

for d in "${DOMAINS[@]}"; do
  json=$(curl -sS -X POST https://fored.id/api/mini-audit \
    -H "Content-Type: application/json" \
    -d "{\"url\":\"${d}\"}")
  echo "$json" | jq -r '[
    .hostname,
    (.score|tostring + "/100"),
    .grade,
    ((.checks_passed|tostring) + "/" + (.checks_total|tostring)),
    ((.ttfb_ms|tostring) + " ms"),
    ((.tls.protocol // "FAIL") + " (" + ((.tls.days_left // "?")|tostring) + "d)"),
    (.top_issues[0].title // "None")
  ] | "| " + join(" | ") + " |"'
done
echo ""
echo "Full 17-point report (<60s Monobank 299 UAH / ~\$6.60) or Base USDC x402: https://fored.id/audit"
