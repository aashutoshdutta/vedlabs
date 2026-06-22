import streamlit as st
import plotly.express as px
from data.api_client import fetch_trials


def render():
    st.title("📊 Analytics Dashboard")
    st.caption("Insights from live India trial data fetched from ClinicalTrials.gov.")

    with st.spinner("Fetching live trials from ClinicalTrials.gov…"):
        trials = fetch_trials()

    if trials.empty:
        st.warning("Could not load trial data from ClinicalTrials.gov. Please try again later.")
        return

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Trials by Status")
        status_counts = trials["status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        fig1 = px.pie(status_counts, names="Status", values="Count",
                      color_discrete_sequence=["#2563eb", "#059669", "#94a3b8"])
        fig1.update_layout(margin=dict(l=0, r=0, t=20, b=0))
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("Trials by Phase")
        phase_counts = trials["phase"].value_counts().reset_index()
        phase_counts.columns = ["Phase", "Count"]
        fig2 = px.bar(phase_counts, x="Phase", y="Count",
                      color="Phase", color_discrete_sequence=px.colors.qualitative.Bold)
        fig2.update_layout(showlegend=False, margin=dict(l=0, r=0, t=20, b=0), plot_bgcolor="#f8fafc")
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Participant Enrolment by Condition Area")
    cond = trials.groupby("condition")["participants"].sum().reset_index()
    cond.columns = ["Condition", "Total Participants"]
    fig3 = px.bar(cond.sort_values("Total Participants"),
                  x="Total Participants", y="Condition", orientation="h",
                  color_discrete_sequence=["#2563eb"])
    fig3.update_layout(height=380, margin=dict(l=0, r=0, t=20, b=0), plot_bgcolor="#f8fafc")
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Funding Agency Breakdown")
    sponsor_counts = trials["sponsor"].value_counts().reset_index()
    sponsor_counts.columns = ["Sponsor", "Trials"]
    st.dataframe(sponsor_counts, use_container_width=True, hide_index=True)
