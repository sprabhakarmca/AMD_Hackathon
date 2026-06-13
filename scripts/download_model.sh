#!/bin/bash
set -e

MODEL_NAME="${1:-Qwen/Qwen2.5-14B-Instruct-AWQ}"
MODEL_DIR="${2:-./models/qwen2.5-14b-awq}"

echo "Downloading model: $MODEL_NAME to $MODEL_DIR"

pip install huggingface_hub[hf_transfer] -q

HF_HUB_ENABLE_HF_TRANSFER=1 huggingface-cli download \
    "$MODEL_NAME" \
    --local-dir "$MODEL_DIR" \
    --local-dir-use-symlinks False

echo "Model downloaded to $MODEL_DIR"
ls -la "$MODEL_DIR"
