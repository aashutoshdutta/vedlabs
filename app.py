import streamlit as st
from pathlib import Path

import views.home as home
import views.trials as trials
import views.hospitals as hospitals
import views.analytics as analytics
import views.api_access as api_access

st.set_page_config(
    page_title="VedLabs – Clinical Trials India",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

css = (Path(__file__).parent / "styles" / "main.css").read_text()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

st.sidebar.markdown("## 🧬 VedLabs")
st.sidebar.markdown("*Clinical Trials Intelligence*")
st.sidebar.divider()
page = st.sidebar.radio(
    "Navigate",
    ["🏠 Home", "🔬 Clinical Trials", "🏥 Hospitals", "📊 Analytics", "🔑 API Access"],
    label_visibility="collapsed",
)
st.sidebar.divider()
st.sidebar.markdown("""
**Data Coverage**
- 10 government hospitals
- 10 active/completed trials
- Updated: June 2026

*Premium API includes 500+ trials & real-time updates.*
""")

PAGES = {
    "🏠 Home": home,
    "🔬 Clinical Trials": trials,
    "🏥 Hospitals": hospitals,
    "📊 Analytics": analytics,
    "🔑 API Access": api_access,
}

PAGES[page].render()
