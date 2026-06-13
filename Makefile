.PHONY: help setup start-vllm start-stack health-check test demo stop clean slides

help:
	@echo "Personalization Hackathon - Commands"
	@echo ""
	@echo "GPU Server (run once before hackathon):"
	@echo "  make download-model    Download Qwen2.5-14B-AWQ model"
	@echo "  make start-vllm        Start vLLM server on port 8000"
	@echo ""
	@echo "Hackathon Machine (after git clone):"
	@echo "  make setup             Create venv & install deps"
	@echo "  make start-stack       Start API + Dashboard + Monitoring"
	@echo "  make health-check      Verify all services"
	@echo "  make stop              Stop all services"
	@echo ""
	@echo "Development:"
	@echo "  make test              Run tests"
	@echo "  make demo              Run demo data generation"
	@echo "  make clean             Clean temporary files"
	@echo "  make slides            Convert slides.md to PDF (requires Marp)"

# GPU Server commands
download-model:
	@bash scripts/download_model.sh

start-vllm:
	@bash scripts/start_vllm.sh

# Hackathon Machine commands
setup:
	@echo "Setting up virtual environment..."
	python -m venv .venv
	.venv\Scripts\pip install --upgrade pip
	.venv\Scripts\pip install poetry
	.venv\Scripts\poetry install

start-stack:
	@bash scripts/start_stack.sh

health-check:
	@bash scripts/health_check.sh

stop:
	@docker-compose down 2>nul || true
	@taskkill /F /IM python.exe 2>nul || true

test:
	@.venv\Scripts\pytest tests/ -v

demo:
	@.venv\Scripts\python scripts/seed_demo.py

clean:
	@if exist .venv rmdir /S /Q .venv
	@if exist data rmdir /S /Q data
	@if exist models rmdir /S /Q models
	@if exist __pycache__ rmdir /S /Q __pycache__
	@for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /S /Q "%%d"
	@echo Clean complete

slides:
	npx @marp-team/marp-cli@latest presentation/slides.md --pdf
