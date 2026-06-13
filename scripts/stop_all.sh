#!/bin/bash

echo "Stopping all services..."

docker-compose down 2>/dev/null || true

pkill -f "uvicorn src.api.main:app" 2>/dev/null || true
pkill -f "streamlit run src/dashboard/app.py" 2>/dev/null || true

echo "All services stopped."
