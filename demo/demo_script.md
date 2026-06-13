# Demo Script (3 Minutes)

## Setup (15s)
- Open Streamlit dashboard at http://localhost:8501
- Show 5 navigation items in sidebar
- Briefly mention: "This dashboard covers live demo, flow comparison, A/B results, observability, and ROI"

## Page 1: Live Journey (45s)
- Select user from dropdown (e.g., user_00005)
- Click "Simulate Journey"
- Watch events appear in real-time
- When dwell is detected → point out: "Real-time popup triggered with LLM explanation"
- Read the explanation: "Since you compared products in electronics..."
- Highlight: "Personalized promo generated in under 500ms"

## Page 2: Flow Comparison (30s)
- Switch tab: "Three intervention flows compared side-by-side"
- Point to chart: "Return visit has 41% conversion — re-engagement wins"
- Point to latency: "Real-time is fastest at 450ms — critical for UX"

## Page 3: A/B Results (30s)
- "A/B test results: Treatment vs Control"
- Point to metrics: "+34% revenue lift, p < 0.01"
- Show segment breakdown: "High-value users see biggest absolute uplift"
- "Price-sensitive users need urgency-driven messaging"

## Page 4: Observability (30s)
- "Production-grade monitoring"
- vLLM latency: "p50=420ms, p99=1.2s on MI300X"
- Intervention funnel: "50K events → 8.2K triggers → 1.85K conversions"
- Cost: "$0.12 per 1k interventions"

## Page 5: ROI Calculator (20s)
- Adjust slider: "At 1M daily sessions..."
- Show incremental revenue: "$4.2M annual"
- "Cost is negligible — $0.12/1k interventions"

## Close (10s)
- Architecture: "LangGraph orchestration, vLLM on ROCm, full observability"
- "Repo includes code, slides, and this demo script"
