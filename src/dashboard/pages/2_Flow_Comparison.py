import streamlit as st
import pandas as pd
import plotly.express as px

st.title("📊 Flow Comparison")
st.markdown("Compare trigger rates, conversion rates, and latency across all 3 intervention flows.")

data = pd.DataFrame({
    "Flow": ["Real-time (dwell)", "Session-end (email)", "Return visit (banner)"],
    "Trigger Rate (%)": [8.2, 12.5, 15.3],
    "Conversion Rate (%)": [28.4, 34.1, 41.2],
    "Avg Latency (ms)": [450, 1200, 520],
    "Revenue per Session ($)": [3.42, 4.15, 4.89],
})

col1, col2 = st.columns(2)

with col1:
    fig = px.bar(
        data, x="Flow", y=["Trigger Rate (%)", "Conversion Rate (%)"],
        barmode="group", title="Trigger & Conversion Rates by Flow",
        color_discrete_sequence=["#636efa", "#00cc96"],
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        data, x="Flow", y=["Avg Latency (ms)", "Revenue per Session ($)"],
        barmode="group", title="Latency & Revenue by Flow",
        color_discrete_sequence=["#ef553b", "#ab63fa"],
    )
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Detailed Metrics")
st.dataframe(data, use_container_width=True)

st.markdown("### Key Insights")
st.markdown("- **Return visit** has highest conversion rate (41.2%) — re-engagement is powerful")
st.markdown("- **Real-time** has lowest latency (450ms) — critical for in-session UX")
st.markdown("- **Session-end** generates highest absolute revenue per session")
