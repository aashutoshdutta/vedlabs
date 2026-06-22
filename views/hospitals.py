import streamlit as st
import pandas as pd
import plotly.express as px
from data.sample_data import HOSPITALS
from data.api_client import fetch_trials


def render():
    st.title("🏥 Government Hospital Directory")
    st.caption("Government and government-aided hospitals with active clinical trial programs.")

    with st.spinner("Fetching live trials from ClinicalTrials.gov…"):
        trials = fetch_trials()

    hosp_df = pd.DataFrame([
        {"Hospital": k, "State": v["state"], "Type": v["type"],
         "Beds": v["beds"], "Active Trials": len(trials[trials["hospital"] == k])}
        for k, v in HOSPITALS.items()
    ])

    c1, c2 = st.columns([2, 1])
    with c1:
        type_filter = st.multiselect("Hospital Type", hosp_df["Type"].unique().tolist(),
                                      default=hosp_df["Type"].unique().tolist())
    with c2:
        sort_by = st.selectbox("Sort by", ["Hospital", "Beds", "Active Trials"])

    hosp_filtered = hosp_df[hosp_df["Type"].isin(type_filter)].sort_values(sort_by, ascending=False)
    st.dataframe(hosp_filtered, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Trials per Hospital")
    fig = px.bar(hosp_filtered.sort_values("Active Trials"),
                 x="Active Trials", y="Hospital", orientation="h",
                 color="Type", color_discrete_map={
                     "Central Government": "#2563eb",
                     "State Government": "#7c3aed",
                     "Government Aided": "#059669",
                 })
    fig.update_layout(height=420, margin=dict(l=0, r=0, t=20, b=0), plot_bgcolor="#f8fafc")
    st.plotly_chart(fig, use_container_width=True)
