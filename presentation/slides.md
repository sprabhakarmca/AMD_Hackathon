---
marp: true
theme: uncover
class:
  - lead
  - invert
---

# AI-Powered Personalization Engine
## Product Recommendations & Personalized Promotions

**Team**: Solo Hackathon
**Role**: Full-stack development, ML, DevOps

**Use Case**: E-commerce cart abandonment reduction using LLM-driven interventions

---

# Problem & Context

**Problem**: Users browse products but leave without purchasing — generic recommendations don't work.

**Target Users**: E-commerce platforms with catalog browsing, cart abandonment, and return visitors

**Why It Matters**:
- 70% of shopping carts are abandoned (~$260B lost annually)
- Generic recommendations have 2-3% CTR
- Personalization can increase revenue by 10-30%

**Mapped Challenge**: AI in Personalization

---

# Solution Overview

## Architecture
```
User Event → LangGraph Orchestrator → 3 Intervention Flows → vLLM (Qwen2.5-14B)
                         ↓
              Streamlit Dashboard + Prometheus/Grafana
```

**AI Approach**: Single LLM call generates ranked products + explanation + promo copy
**Key Technologies**: vLLM (ROCm MI300X), LangGraph, FastAPI, Streamlit, Prometheus/Grafana

**Built During Hackathon**:
- 3 intervention flows (real-time, session-end, return-visit)
- A/B simulation framework with statistical analysis
- Production-grade observability (4 Grafana dashboards)
- Configuration-driven architecture (zero hardcoding)

---

# Model Insights

**Model**: Qwen2.5-14B-Instruct-AWQ (4-bit quantized)
**Hardware**: AMD MI300X (gfx942, 192GB HBM3) via ROCm 6.1

| Metric | Value |
|--------|-------|
| Tokens per request | ~500 (prompt) + ~150 (completion) |
| End-to-end latency | p50: 420ms, p99: 1.2s |
| GPU memory usage | 14.2 GB of 192 GB |
| Tokens/sec | 54.3 tok/s |
| Throughput | ~2.3 requests/sec |

**Dataset**: Synthetic (1000 users, 5000 products, 50K sessions)

---

# Impact & Demo Summary

**Expected Impact**:
- Revenue lift: +34.2% vs control
- Conversion lift: +29.8%
- At 1M sessions/day: $4.2M incremental annual revenue

**Key Differentiators**:
1. Single LLM call = ranking + explanation + promotion
2. LangGraph visual orchestration with A/B routing
3. Production-grade observability (4 Grafana dashboards)
4. vLLM on AMD ROCm — enterprise-grade inference

**Demo Flow**: Live journey → Flow comparison → A/B results → Observability → ROI calculator

**Future Extensions**:
- Multi-model orchestration (specialized models per task)
- Real-time streaming with WebSockets
- Fine-tuning on user behavior data
- A/B test integration with production traffic
