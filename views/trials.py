import streamlit as st
from data.api_client import fetch_trials


def render():
    st.title("🔬 Clinical Trials Explorer")
    st.caption("Browse India-based clinical trials fetched live from ClinicalTrials.gov.")

    with st.spinner("Fetching live trials from ClinicalTrials.gov…"):
        trials = fetch_trials()

    if trials.empty:
        st.warning("Could not load trial data from ClinicalTrials.gov. Please try again later.")
        return

    with st.expander("🔍 Filters", expanded=True):
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            status_filter = st.multiselect("Status", trials["status"].unique().tolist(),
                                            default=trials["status"].unique().tolist())
        with fc2:
            phase_filter = st.multiselect("Phase", trials["phase"].unique().tolist(),
                                           default=trials["phase"].unique().tolist())
        with fc3:
            condition_filter = st.multiselect("Condition Area", trials["condition"].unique().tolist(),
                                               default=trials["condition"].unique().tolist())
        search = st.text_input("Search by keyword (title / hospital / sponsor)")

    filtered = trials[
        trials["status"].isin(status_filter) &
        trials["phase"].isin(phase_filter) &
        trials["condition"].isin(condition_filter)
    ]
    if search:
        mask = filtered.apply(lambda r: search.lower() in r.to_string().lower(), axis=1)
        filtered = filtered[mask]

    st.markdown(f"**{len(filtered)} trial(s) found**")

    for _, row in filtered.iterrows():
        badge_class = {
            "Active": "badge-active",
            "Recruiting": "badge-recruiting",
            "Completed": "badge-completed",
        }.get(row["status"], "badge-completed")
        st.markdown(f"""
        <div style='border:1px solid #e2e8f0;border-radius:10px;padding:1rem 1.2rem;margin-bottom:0.8rem;background:#fff;'>
            <div style='display:flex;justify-content:space-between;align-items:center;'>
                <span style='font-weight:700;font-size:1rem;color:#1e293b;'>{row['title']}</span>
                <span class='{badge_class}'>{row['status']}</span>
            </div>
            <div style='color:#64748b;font-size:0.85rem;margin-top:0.3rem;'>
                🏥 {row['hospital']} &nbsp;|&nbsp; 📋 {row['phase']} &nbsp;|&nbsp;
                💊 {row['condition']} &nbsp;|&nbsp; 👥 {row['participants']:,} participants
            </div>
            <div style='color:#94a3b8;font-size:0.78rem;margin-top:0.2rem;'>
                ID: {row['id']} &nbsp;|&nbsp; Sponsor: {row['sponsor']} &nbsp;|&nbsp;
                {row['start']} → {row['end']}
            </div>
        </div>
        """, unsafe_allow_html=True)
