import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

st.title("🔍 Observability")
st.markdown("Monitor system performance, vLLM metrics, and intervention pipeline health.")

tab1, tab2, tab3 = st.tabs(["vLLM Performance", "Intervention Funnel", "System Health"])

with tab1:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("p50 Latency", "420ms", "-15ms")
    col2.metric("p99 Latency", "1.2s", "-80ms")
    col3.metric("Tokens/sec", "54.3", "+3.2")
    col4.metric("GPU Memory", "14.2 GB", "of 192 GB")

    times = [datetime.now() - timedelta(minutes=i * 5) for i in range(20)]
    times.reverse()
    latencies = [random.uniform(0.3, 0.7) for _ in range(20)]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=times, y=latencies,
        mode="lines+markers", name="Latency (s)",
        line=dict(color="#636efa", width=2),
    ))
    fig.update_layout(title="vLLM Request Latency Over Time (Last 100 min)")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    fig = go.Figure(go.Funnel(
        y=["Events Ingested", "Interventions Triggered", "Displayed", "Clicked", "Converted"],
        x=[50000, 8200, 6800, 3100, 1850],
        textinfo="value+percent initial",
        marker=dict(color=["#636efa", "#ab63fa", "#00cc96", "#ffa15a", "#ef553b"]),
    ))
    fig.update_layout(title="Intervention Funnel")
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Cache Hit Rate", "87%", "+2.5%")
        st.metric("Error Rate", "0.3%", "-0.1%")
    with col2:
        st.metric("Cost / 1k Interventions", "$0.12", "-$0.02")
        st.metric("Active Sessions", "1,423", "+89")
