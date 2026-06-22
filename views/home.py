import streamlit as st
from data.api_client import fetch_trials


def render():
    st.markdown("""
    <div class="hero">
        <h1>🧬 VedLabs</h1>
        <p>India's premier intelligence platform for government-funded clinical trials.<br>
        Empowering researchers, pharma companies, and healthcare professionals with structured,
        reliable trial data from ICMR, DBT, DST, BIRAC & CSIR funded institutions.</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown('<div class="stat-card"><h3>500+</h3><p>Clinical Trials (Premium)</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="stat-card"><h3>120+</h3><p>Government Hospitals</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="stat-card"><h3>28</h3><p>States & UTs Covered</p></div>', unsafe_allow_html=True)
    with c4:
        st.markdown('<div class="stat-card"><h3>6</h3><p>Funding Agencies</p></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("Why VedLabs?")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("#### 🎯 Curated Data")
        st.write("All trials are sourced from CTRI (Clinical Trials Registry – India) and verified against official hospital records.")
    with col2:
        st.markdown("#### ⚡ Real-time API")
        st.write("Premium API subscribers receive live updates the moment a trial status changes, with webhooks and batch exports.")
    with col3:
        st.markdown("#### 🔒 Compliance-Ready")
        st.write("Data structured per ICMR and CDSCO guidelines. Export in JSON, CSV, or HL7 FHIR formats.")

    st.markdown("---")
    st.subheader("Recent Trials (Preview)")
    with st.spinner("Fetching live trials from ClinicalTrials.gov…"):
        trials = fetch_trials()
    if trials.empty:
        st.warning("Could not load trial data from ClinicalTrials.gov. Please try again later.")
        return
    preview = trials[["id", "title", "hospital", "status", "phase"]].head(5)
    st.dataframe(preview, use_container_width=True, hide_index=True)
    st.caption(f"*Showing 5 of {len(trials)} India trials fetched live from ClinicalTrials.gov.*")
