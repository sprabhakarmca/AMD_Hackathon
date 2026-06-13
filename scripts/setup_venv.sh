#!/bin/bash
set -e

echo "Setting up virtual environment..."
python -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install poetry

poetry install --no-interaction

echo ""
echo "Virtual environment ready!"
echo "Activate with: source .venv/bin/activate"
