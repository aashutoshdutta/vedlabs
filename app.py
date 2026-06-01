import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
import re

st.set_page_config(
    page_title="VedLabs – Clinical Trials India",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- CSS ----------
st.markdown("""
<style>
    [data-testid="stSidebar"] { background-color: #0f172a; }
    [data-testid="stSidebar"] * { color: #e2e8f0 !important; }
    .hero { background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%);
            color: white; padding: 3rem 2rem; border-radius: 12px; margin-bottom: 2rem; }
    .hero h1 { font-size: 2.6rem; font-weight: 800; margin-bottom: 0.4rem; }
    .hero p  { font-size: 1.1rem; color: #94a3b8; }
    .stat-card { background: #f8fafc; border-left: 4px solid #2563eb;
                 padding: 1rem 1.5rem; border-radius: 8px; }
    .stat-card h3 { margin: 0; font-size: 1.8rem; color: #2563eb; }
    .stat-card p  { margin: 0; color: #64748b; font-size: 0.9rem; }
    .badge-active   { background:#dcfce7; color:#166534; padding:3px 10px;
                      border-radius:12px; font-size:0.78rem; font-weight:600; }
    .badge-recruiting { background:#dbeafe; color:#1e40af; padding:3px 10px;
                        border-radius:12px; font-size:0.78rem; font-weight:600; }
    .badge-completed  { background:#f1f5f9; color:#475569; padding:3px 10px;
                        border-radius:12px; font-size:0.78rem; font-weight:600; }
    .api-box { border:2px solid #2563eb; border-radius:12px; padding:2rem;
               background:#eff6ff; margin-bottom:1.5rem; }
</style>
""", unsafe_allow_html=True)

# ---------- Sample data ----------
TRIALS = pd.DataFrame([
    {"id": "CTRI/2024/01/081234", "title": "Phase III RCT of Novel Insulin Analogue in T2DM",
     "hospital": "AIIMS New Delhi", "state": "Delhi", "phase": "Phase III",
     "status": "Recruiting", "sponsor": "ICMR", "start": "2024-01-15",
     "end": "2026-01-14", "participants": 1200, "condition": "Type 2 Diabetes"},
    {"id": "CTRI/2024/03/082910", "title": "Efficacy of Yoga Therapy in Chronic Lower Back Pain",
     "hospital": "PGI Chandigarh", "state": "Punjab", "phase": "Phase II",
     "status": "Active", "sponsor": "DST", "start": "2024-03-01",
     "end": "2025-08-31", "participants": 300, "condition": "Musculoskeletal"},
    {"id": "CTRI/2023/11/079100", "title": "Immunotherapy Combination in Non-Small Cell Lung Cancer",
     "hospital": "Tata Memorial Hospital Mumbai", "state": "Maharashtra", "phase": "Phase II",
     "status": "Recruiting", "sponsor": "DBT", "start": "2023-11-20",
     "end": "2026-11-19", "participants": 450, "condition": "Oncology"},
    {"id": "CTRI/2024/06/085500", "title": "mRNA Vaccine Against Dengue Fever",
     "hospital": "NIMHANS Bengaluru", "state": "Karnataka", "phase": "Phase I",
     "status": "Recruiting", "sponsor": "BIRAC", "start": "2024-06-10",
     "end": "2025-06-09", "participants": 150, "condition": "Infectious Disease"},
    {"id": "CTRI/2022/07/063400", "title": "Telemedicine-Assisted Hypertension Management",
     "hospital": "SGPGI Lucknow", "state": "Uttar Pradesh", "phase": "Phase III",
     "status": "Completed", "sponsor": "ICMR", "start": "2022-07-01",
     "end": "2024-06-30", "participants": 2000, "condition": "Cardiovascular"},
    {"id": "CTRI/2024/02/082100", "title": "Phytomedicine Trial for Drug-Resistant Tuberculosis",
     "hospital": "NRS Medical College Kolkata", "state": "West Bengal", "phase": "Phase II",
     "status": "Active", "sponsor": "CSIR", "start": "2024-02-14",
     "end": "2025-12-31", "participants": 600, "condition": "Infectious Disease"},
    {"id": "CTRI/2024/04/083700", "title": "AI-Guided Diagnosis in Diabetic Retinopathy",
     "hospital": "AIIMS Jodhpur", "state": "Rajasthan", "phase": "Observational",
     "status": "Recruiting", "sponsor": "DBT", "start": "2024-04-01",
     "end": "2025-03-31", "participants": 800, "condition": "Ophthalmology"},
    {"id": "CTRI/2023/09/076500", "title": "Gene Therapy for Sickle Cell Disease",
     "hospital": "Christian Medical College Vellore", "state": "Tamil Nadu", "phase": "Phase I",
     "status": "Active", "sponsor": "DBT", "start": "2023-09-01",
     "end": "2026-08-31", "participants": 60, "condition": "Haematology"},
    {"id": "CTRI/2024/05/084900", "title": "Gut Microbiome Modulation in Childhood Malnutrition",
     "hospital": "NIMR New Delhi", "state": "Delhi", "phase": "Phase II",
     "status": "Recruiting", "sponsor": "ICMR", "start": "2024-05-01",
     "end": "2026-04-30", "participants": 500, "condition": "Nutrition"},
    {"id": "CTRI/2024/01/081900", "title": "Novel Antibiotic Against MDR-E.coli UTI",
     "hospital": "JIPMER Puducherry", "state": "Puducherry", "phase": "Phase III",
     "status": "Recruiting", "sponsor": "BIRAC", "start": "2024-01-20",
     "end": "2025-07-19", "participants": 720, "condition": "Infectious Disease"},
])

HOSPITALS = {
    "AIIMS New Delhi": {"state": "Delhi", "type": "Central Government", "beds": 2478},
    "PGI Chandigarh": {"state": "Punjab", "type": "Central Government", "beds": 1955},
    "Tata Memorial Hospital Mumbai": {"state": "Maharashtra", "type": "Government Aided", "beds": 629},
    "NIMHANS Bengaluru": {"state": "Karnataka", "type": "Central Government", "beds": 800},
    "SGPGI Lucknow": {"state": "Uttar Pradesh", "type": "State Government", "beds": 1200},
    "NRS Medical College Kolkata": {"state": "West Bengal", "type": "State Government", "beds": 1800},
    "AIIMS Jodhpur": {"state": "Rajasthan", "type": "Central Government", "beds": 720},
    "Christian Medical College Vellore": {"state": "Tamil Nadu", "type": "Government Aided", "beds": 2600},
    "NIMR New Delhi": {"state": "Delhi", "type": "Central Government", "beds": 300},
    "JIPMER Puducherry": {"state": "Puducherry", "type": "Central Government", "beds": 1837},
}

# ---------- Sidebar ----------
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

# ==================== HOME ====================
if page == "🏠 Home":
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
    preview = TRIALS[["id", "title", "hospital", "status", "phase"]].head(5)
    st.dataframe(preview, use_container_width=True, hide_index=True)
    st.caption("*Showing 5 of 500+ trials available in the premium plan.*")

# ==================== CLINICAL TRIALS ====================
elif page == "🔬 Clinical Trials":
    st.title("🔬 Clinical Trials Explorer")
    st.caption("Browse government-funded clinical trials across India (demo dataset – 10 trials shown).")

    with st.expander("🔍 Filters", expanded=True):
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            status_filter = st.multiselect("Status", TRIALS["status"].unique().tolist(),
                                            default=TRIALS["status"].unique().tolist())
        with fc2:
            phase_filter = st.multiselect("Phase", TRIALS["phase"].unique().tolist(),
                                           default=TRIALS["phase"].unique().tolist())
        with fc3:
            condition_filter = st.multiselect("Condition Area", TRIALS["condition"].unique().tolist(),
                                               default=TRIALS["condition"].unique().tolist())
        search = st.text_input("Search by keyword (title / hospital / sponsor)")

    filtered = TRIALS[
        TRIALS["status"].isin(status_filter) &
        TRIALS["phase"].isin(phase_filter) &
        TRIALS["condition"].isin(condition_filter)
    ]
    if search:
        mask = filtered.apply(lambda r: search.lower() in r.to_string().lower(), axis=1)
        filtered = filtered[mask]

    st.markdown(f"**{len(filtered)} trial(s) found**")

    for _, row in filtered.iterrows():
        with st.container():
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

# ==================== HOSPITALS ====================
elif page == "🏥 Hospitals":
    st.title("🏥 Government Hospital Directory")
    st.caption("Government and government-aided hospitals with active clinical trial programs.")

    hosp_df = pd.DataFrame([
        {"Hospital": k, "State": v["state"], "Type": v["type"],
         "Beds": v["beds"], "Active Trials": len(TRIALS[TRIALS["hospital"] == k])}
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

# ==================== ANALYTICS ====================
elif page == "📊 Analytics":
    st.title("📊 Analytics Dashboard")
    st.caption("Insights from the VedLabs trial database (demo data).")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Trials by Status")
        status_counts = TRIALS["status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        fig1 = px.pie(status_counts, names="Status", values="Count",
                      color_discrete_sequence=["#2563eb", "#059669", "#94a3b8"])
        fig1.update_layout(margin=dict(l=0, r=0, t=20, b=0))
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("Trials by Phase")
        phase_counts = TRIALS["phase"].value_counts().reset_index()
        phase_counts.columns = ["Phase", "Count"]
        fig2 = px.bar(phase_counts, x="Phase", y="Count",
                      color="Phase", color_discrete_sequence=px.colors.qualitative.Bold)
        fig2.update_layout(showlegend=False, margin=dict(l=0, r=0, t=20, b=0), plot_bgcolor="#f8fafc")
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Participant Enrolment by Condition Area")
    cond = TRIALS.groupby("condition")["participants"].sum().reset_index()
    cond.columns = ["Condition", "Total Participants"]
    fig3 = px.bar(cond.sort_values("Total Participants"),
                  x="Total Participants", y="Condition", orientation="h",
                  color_discrete_sequence=["#2563eb"])
    fig3.update_layout(height=380, margin=dict(l=0, r=0, t=20, b=0), plot_bgcolor="#f8fafc")
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Funding Agency Breakdown")
    sponsor_counts = TRIALS["sponsor"].value_counts().reset_index()
    sponsor_counts.columns = ["Sponsor", "Trials"]
    st.dataframe(sponsor_counts, use_container_width=True, hide_index=True)

# ==================== API ACCESS ====================
elif page == "🔑 API Access":
    st.title("🔑 Request API Access")

    st.markdown("""
    <div class="api-box">
        <h3 style='color:#1e40af;margin-top:0;'>VedLabs Premium API</h3>
        <p style='color:#1e3a8a;'>Get programmatic access to our full database of 500+ clinical trials across
        120+ government hospitals in India. Real-time updates, batch export, and FHIR-compatible endpoints.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("#### 📦 Starter – ₹4,999/mo")
        st.markdown("- 10,000 API calls/month\n- JSON / CSV export\n- Email support\n- Historical data (1 year)")
    with col2:
        st.markdown("#### 🚀 Professional – ₹14,999/mo")
        st.markdown("- 100,000 API calls/month\n- Real-time webhooks\n- HL7 FHIR support\n- Priority support\n- Historical data (5 years)")
    with col3:
        st.markdown("#### 🏢 Enterprise – Custom")
        st.markdown("- Unlimited API calls\n- Dedicated endpoint\n- On-premise option\n- SLA guarantee\n- Dedicated account manager")

    st.markdown("---")
    st.subheader("Submit Access Request")

    with st.form("api_request_form", clear_on_submit=True):
        fc1, fc2 = st.columns(2)
        with fc1:
            name = st.text_input("Full Name *")
            email = st.text_input("Work Email *")
            org = st.text_input("Organisation / Company *")
        with fc2:
            plan = st.selectbox("Plan of Interest *", ["Starter – ₹4,999/mo", "Professional – ₹14,999/mo", "Enterprise – Custom"])
            use_case = st.selectbox("Primary Use Case *", [
                "Pharmaceutical R&D", "Academic Research", "Healthcare Analytics",
                "Clinical Decision Support", "Regulatory / Compliance", "Other",
            ])
            phone = st.text_input("Phone Number (optional)")

        message = st.text_area("Tell us about your project (optional)", height=100)
        consent = st.checkbox("I agree to VedLabs Terms of Service and Privacy Policy *")
        submitted = st.form_submit_button("🚀 Submit Request", use_container_width=True)

        if submitted:
            errors = []
            if not name.strip():
                errors.append("Full Name is required.")
            if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                errors.append("A valid work email is required.")
            if not org.strip():
                errors.append("Organisation is required.")
            if not consent:
                errors.append("You must agree to the Terms of Service.")
            if errors:
                for e in errors:
                    st.error(e)
            else:
                st.success(f"""
                ✅ **Request received, {name.split()[0]}!**

                Our team will review your application and send API credentials to **{email}** within **2 business days**.

                **Reference:** VL-{abs(hash(email + org)) % 100000:05d}
                """)
                st.balloons()

    st.markdown("---")
    st.subheader("API Documentation Preview")
    st.code("""
# Example: List active clinical trials
GET https://api.vedlabs.in/v1/trials?status=recruiting&limit=50

Headers:
  X-API-Key: YOUR_API_KEY
  Accept: application/json

# Response
{
  "total": 312,
  "page": 1,
  "data": [
    {
      "id": "CTRI/2024/01/081234",
      "title": "Phase III RCT of Novel Insulin Analogue in T2DM",
      "hospital": "AIIMS New Delhi",
      "status": "Recruiting",
      "phase": "Phase III",
      "sponsor": "ICMR",
      "participants": 1200,
      ...
    }
  ]
}
""", language="http")
