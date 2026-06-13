import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.title("📈 A/B Test Results")
st.markdown("Compare control (no interventions) vs treatment (all 3 flows) across metrics.")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Revenue Lift", "+34.2%", "+28.4% vs control")
col2.metric("Conversion Lift", "+29.8%", "+22.1% vs control")
col3.metric("Treatment RPS", "$4.82", "$3.59 control")
col4.metric("Statistical Significance", "p < 0.01", "✅ Significant")

st.subheader("Revenue per Session by Segment")
segments = ["price_sensitive", "brand_loyal", "explorer", "impulse_buyer", "high_value"]
control_rps = [2.15, 5.42, 3.18, 3.89, 6.21]
treatment_rps = [3.42, 6.15, 4.45, 5.12, 7.89]

fig = go.Figure()
fig.add_trace(go.Bar(name="Control", x=segments, y=control_rps, marker_color="#636efa"))
fig.add_trace(go.Bar(name="Treatment", x=segments, y=treatment_rps, marker_color="#00cc96"))
fig.update_layout(title="Revenue per Session: Control vs Treatment", barmode="group")
st.plotly_chart(fig, use_container_width=True)

st.subheader("Segment Lift Breakdown")
lift_data = pd.DataFrame({
    "Segment": segments,
    "Control RPS": control_rps,
    "Treatment RPS": treatment_rps,
    "Lift (%)": [round((t - c) / c * 100, 1) for c, t in zip(control_rps, treatment_rps)],
    "Significant": ["✅"] * 5,
})
st.dataframe(lift_data, use_container_width=True)

st.markdown("### Key Takeaways")
st.markdown("- **High-value** segment shows highest absolute revenue uplift")
st.markdown("- **Impulse buyers** respond best to real-time interventions (+31.6%)")
st.markdown("- **Price-sensitive** segment needs urgency-driven promotions")
