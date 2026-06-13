#!/bin/bash
set -e

VLLM_HOST="${VLLM_HOST:-localhost}"

echo "=== Health Checks ==="
echo ""

check() {
    local name="$1"
    local url="$2"
    local expected="${3:-200}"

    status=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 3 "$url" 2>/dev/null || echo "000")

    if [ "$status" = "$expected" ]; then
        echo "  ✓ $name ($url)"
    else
        echo "  ✗ $name ($url) - Status: $status"
        return 1
    fi
}

check "vLLM API" "http://$VLLM_HOST:8000/v1/models"
check "FastAPI Health" "http://localhost:8080/health"
check "FastAPI Metrics" "http://localhost:8080/metrics"
check "Streamlit Dashboard" "http://localhost:8501/_stcore/health" 200 || true
check "Prometheus" "http://localhost:9090/-/healthy" 200 || true
check "Grafana" "http://localhost:3000/api/health" 200 || true

echo ""
echo "=== All Checks Complete ==="
