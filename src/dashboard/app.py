import streamlit as st

st.set_page_config(
    page_title="AI Personalization Engine",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.sidebar.title("🎯 AI Personalization")
st.sidebar.markdown("---")
st.sidebar.markdown("### Navigation")

pages = {
    "Live Journey": "pages/1_Live_Journey",
    "Flow Comparison": "pages/2_Flow_Comparison",
    "A/B Results": "pages/3_AB_Results",
    "Observability": "pages/4_Observability",
    "ROI Calculator": "pages/5_ROI_Calculator",
}

for page_name, page_path in pages.items():
    st.sidebar.page_link(page_path, label=page_name)

st.sidebar.markdown("---")
st.sidebar.markdown("**Hackathon Submission**")
st.sidebar.markdown("AI in Personalization")
st.sidebar.markdown("Product Recommendations & Promotions")
