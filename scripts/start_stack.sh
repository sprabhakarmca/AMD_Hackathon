#!/bin/bash
set -e

if [ -z "$VLLM_HOST" ]; then
    echo "ERROR: VLLM_HOST not set."
    echo "Usage: export VLLM_HOST=<GPU_SERVER_IP>"
    echo "Example: export VLLM_HOST=10.0.1.50"
    exit 1
fi

export APP_ENV="${APP_ENV:-hackathon}"

echo "Starting Personalization Hackathon Stack..."
echo "  vLLM Host: $VLLM_HOST"
echo "  Environment: $APP_ENV"

echo "Starting observability stack (Prometheus + Grafana)..."
docker-compose -f docker-compose.yml -f docker-compose.hackathon.yml up -d 2>/dev/null || {
    echo "Docker not available. Skipping observability stack."
    echo "Run Prometheus and Grafana manually if needed."
}

sleep 3

echo "Starting FastAPI API server..."
uvicorn src.api.main:app --host 0.0.0.0 --port 8080 --reload &
API_PID=$!

sleep 2

echo "Starting Streamlit dashboard..."
streamlit run src/dashboard/app.py \
    --server.address 0.0.0.0 \
    --server.port 8501 \
    --server.headless true &
DASHBOARD_PID=$!

echo ""
echo "=== Stack Started ==="
echo "API:        http://localhost:8080"
echo "Dashboard:  http://localhost:8501"
echo "Prometheus: http://localhost:9090"
echo "Grafana:    http://localhost:3000 (admin/admin)"
echo ""
echo "PIDs: API=$API_PID, Dashboard=$DASHBOARD_PID"
echo "Press Ctrl+C to stop all"

trap "kill $API_PID $DASHBOARD_PID 2>/dev/null; docker-compose down 2>/dev/null; exit" EXIT INT TERM

wait
