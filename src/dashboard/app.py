import streamlit as st

st.set_page_config(
    page_title="AI Personalization Engine",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

pages = [
    st.Page("pages/1_Live_Journey.py", title="Live Journey", icon="🔄"),
    st.Page("pages/2_Flow_Comparison.py", title="Flow Comparison", icon="📊"),
    st.Page("pages/3_AB_Results.py", title="A/B Results", icon="📈"),
    st.Page("pages/4_Observability.py", title="Observability", icon="🔍"),
    st.Page("pages/5_ROI_Calculator.py", title="ROI Calculator", icon="💰"),
]

pg = st.navigation(pages)
pg.run()

st.sidebar.title("🎯 AI Personalization")
st.sidebar.markdown("---")
st.sidebar.markdown("**Hackathon Submission**")
st.sidebar.markdown("AI in Personalization")
st.sidebar.markdown("Product Recommendations & Promotions")
