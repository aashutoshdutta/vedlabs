import re
import streamlit as st


def render():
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
            plan = st.selectbox("Plan of Interest *", [
                "Starter – ₹4,999/mo", "Professional – ₹14,999/mo", "Enterprise – Custom",
            ])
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
