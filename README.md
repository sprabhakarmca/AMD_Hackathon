# AI Personalization Hackathon

LLM-powered product recommendations and personalized promotions using vLLM on AMD MI300X (ROCm) with LangGraph orchestration.

## Quick Start

### Prerequisites
- AMD GPU server with ROCm 6.1+ (MI300X/gfx942)
- Hackathon machine (laptop/VM) with Python 3.11+, Docker

### 1. GPU Server Setup (Run Once)

```bash
git clone <repo-url> && cd personalization-hackathon

# Download model (15-30 min)
make download-model

# Start vLLM server (keep running in tmux)
tmux new -s vllm
make start-vllm
# Ctrl+B, D to detach
```

### 2. Hackathon Machine Setup

```bash
git clone <repo-url> && cd personalization-hackathon

# Configure GPU server IP
export VLLM_HOST=<MI300X_PRIVATE_IP>
export APP_ENV=hackathon

# Setup & start
make setup
make start-stack
make health-check
```

### 3. Access Points
| Service | URL |
|---------|-----|
| Dashboard | http://localhost:8501 |
| API Docs | http://localhost:8080/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 (admin/admin) |

## Architecture

```
user event → LangGraph Orchestrator
                ├── classify_node (event type detection)
                ├── route_node (A/B variant assignment)
                ├── realtime_node (dwell detection → LLM → popup)
                ├── session_end_node (session analysis → email)
                ├── return_visit_node (history lookback → banner)
                └── aggregate_node (dedup + collect)
```

## Tech Stack
- **LLM**: Qwen2.5-14B-Instruct-AWQ via vLLM on AMD MI300X (ROCm)
- **Orchestration**: LangGraph StateGraph with conditional edges
- **API**: FastAPI (Python 3.11)
- **Dashboard**: Streamlit (5 pages)
- **Monitoring**: Prometheus + Grafana
- **Config**: Layered YAML + env vars (zero hardcoding)

## Project Structure
```
src/config_loader.py   # Configuration loading
src/data/              # Models, generators, features
src/vllm_client/       # LLM client, prompts, parser, fallback
src/intervention/      # 3 intervention flows
src/orchestrator/      # LangGraph state, nodes, graph
src/simulation/        # Journey sim, A/B framework, lift
src/api/               # FastAPI routes, middleware
src/dashboard/         # Streamlit multipage app
scripts/               # Setup, start, health check scripts
monitoring/            # Prometheus + Grafana configs
```

## Configuration
All parameters in `config/settings.yaml`. Override per environment:
- `config/environments/local.yaml` - local development
- `config/environments/hackathon.yaml` - hackathon env

Override any value via environment variables (e.g., `VLLM_HOST`, `REDIS_HOST`).

## Submission
- Code: This repository
- Slides: `presentation/slides.md` → PDF via Marp
- Demo: `demo/demo_script.md` - 3-min recorded walkthrough
