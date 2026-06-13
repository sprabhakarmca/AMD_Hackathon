#!/bin/bash
set -e

MODEL_DIR="${1:-./models/qwen2.5-14b-awq}"
HOST="${2:-0.0.0.0}"
PORT="${3:-8000}"
GPU_MEMORY_UTIL="${4:-0.85}"
MAX_MODEL_LEN="${5:-8192}"

echo "Starting vLLM server (MI300X / ROCm)..."
echo "  Model: $MODEL_DIR"
echo "  Host: $HOST:$PORT"
echo "  GPU Memory Util: $GPU_MEMORY_UTIL"
echo "  Max Model Len: $MAX_MODEL_LEN"

if [ ! -d "$MODEL_DIR" ]; then
    echo "ERROR: Model directory not found: $MODEL_DIR"
    echo "Run scripts/download_model.sh first"
    exit 1
fi

export HIP_VISIBLE_DEVICES=0
export PYTORCH_ROCM_ARCH=gfx942
export VLLM_WORKER_MULTIPROC_METHOD=spawn

python -m vllm.entrypoints.openai.api_server \
    --model "$MODEL_DIR" \
    --host "$HOST" \
    --port "$PORT" \
    --dtype auto \
    --max-model-len "$MAX_MODEL_LEN" \
    --gpu-memory-utilization "$GPU_MEMORY_UTIL" \
    --tensor-parallel-size 1 \
    --enable-auto-tool-choice \
    --tool-call-parser hermes \
    --served-model-name qwen2.5-14b-instruct-awq \
    --trust-remote-code \
    --disable-log-requests

echo "vLLM server stopped."
