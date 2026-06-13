import streamlit as st
import random
import pandas as pd
from datetime import datetime, timedelta

st.title("🔄 Live User Journey")
st.markdown("Simulate a user browsing session and watch real-time intervention triggers.")

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("User Selector")
    user_id = st.selectbox(
        "Choose a user",
        [f"user_{i:05d}" for i in range(1, 20)],
        index=0,
    )
    segment = random.choice(["price_sensitive", "brand_loyal", "explorer", "impulse_buyer", "high_value"])
    st.info(f"**Segment**: {segment}")
    st.info(f"**Price Sensitivity**: {random.uniform(0.2, 0.9):.2f}")

    if st.button("▶ Simulate Journey", type="primary", use_container_width=True):
        st.session_state["simulating"] = True
        st.session_state["events"] = []

    st.subheader("Intervention Flows")
    st.checkbox("Real-time (dwell detection)", value=True, disabled=True)
    st.checkbox("Session-end (email/push)", value=True, disabled=True)
    st.checkbox("Return visit (hero banner)", value=True, disabled=True)

with col2:
    st.subheader("Live Event Stream")

    event_types = ["view", "add_to_cart", "search", "purchase"]
    categories = ["electronics", "apparel", "home"]

    if st.session_state.get("simulating"):
        placeholder = st.empty()
        events_data = []

        for i in range(10):
            event_type = random.choices(event_types, weights=[0.5, 0.2, 0.2, 0.1], k=1)[0]
            category = random.choice(categories)
            timestamp = datetime.now() + timedelta(seconds=i * 15)

            events_data.append({
                "Time": timestamp.strftime("%H:%M:%S"),
                "Event": event_type,
                "Category": category,
                "Product": f"SKU_{random.randint(1000, 9999)}",
            })

            df = pd.DataFrame(events_data)
            placeholder.dataframe(df, use_container_width=True)

            if event_type == "view" and i >= 3:
                st.success(f"🎯 **Real-time Intervention Triggered!**")
                st.info(f"*Since you compared products in {category}...*")
                st.markdown(f"**Promo**: 15% off your favorite {category} picks")
                break

        if i == 9:
            st.warning("Session ended without intervention (control variant)")

        if st.button("Reset"):
            st.session_state["simulating"] = False
            st.rerun()
    else:
        st.info("👈 Select a user and click 'Simulate Journey' to begin")
