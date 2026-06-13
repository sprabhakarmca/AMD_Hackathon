import streamlit as st
import plotly.express as px
import pandas as pd

st.title("💰 ROI Calculator")
st.markdown("Project annual revenue impact based on your business parameters.")

col1, col2 = st.columns(2)

with col1:
    daily_sessions = st.slider("Daily Active Sessions", 10000, 1000000, 100000, step=10000)
    avg_order_value = st.slider("Avg Order Value ($)", 20, 200, 50, step=5)
    current_conversion = st.slider("Current Conversion Rate (%)", 0.5, 5.0, 2.0, step=0.1)

with col2:
    intervention_lift = st.slider("Expected Intervention Lift (%)", 10, 80, 34, step=5)
    intervention_cost_per_1k = st.slider("Cost per 1k Interventions ($)", 0.05, 1.0, 0.12, step=0.01)
    intervention_coverage = st.slider("% Sessions Intervention Applied", 10, 100, 40, step=5)

current_revenue = daily_sessions * avg_order_value * (current_conversion / 100)
new_conversion = current_conversion * (1 + intervention_lift / 100)
new_revenue = daily_sessions * avg_order_value * (new_conversion / 100)
incremental_daily = new_revenue - current_revenue
incremental_annual = incremental_daily * 365
daily_cost = (daily_sessions * intervention_coverage / 100) * intervention_cost_per_1k
annual_cost = daily_cost * 365
net_annual = incremental_annual - annual_cost

st.subheader("Projected Annual Impact")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Current Daily Revenue", f"${current_revenue:,.0f}")
col2.metric("Projected Daily Revenue", f"${new_revenue:,.0f}")
col3.metric("Incremental Annual Revenue", f"${incremental_annual:,.0f}", f"+{intervention_lift}%")
col4.metric("Net Annual (after costs)", f"${net_annual:,.0f}")

st.subheader("Revenue Projection (Monthly)")
months = [f"Month {i+1}" for i in range(12)]
current_series = [current_revenue * 30] * 12
incremental_series = [current_revenue * 30 * (intervention_lift / 100) for i in range(12)]

df = pd.DataFrame({
    "Month": months,
    "Current Revenue": current_series,
    "Incremental Revenue": incremental_series,
})
fig = px.area(df, x="Month", y=["Current Revenue", "Incremental Revenue"],
              title="Monthly Revenue Projection")
st.plotly_chart(fig, use_container_width=True)

st.info(f"**Payback Period**: Less than 1 day — cost per intervention (${intervention_cost_per_1k:.2f}/1k) is negligible vs avg order value (${avg_order_value})")
