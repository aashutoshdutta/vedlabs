import requests
import pandas as pd
import streamlit as st

_API_URL = "https://clinicaltrials.gov/api/v2/studies"
_PAGE_SIZE = 100

_STATUS_MAP = {
    "RECRUITING": "Recruiting",
    "ACTIVE_NOT_RECRUITING": "Active",
    "ENROLLING_BY_INVITATION": "Active",
    "COMPLETED": "Completed",
    "NOT_YET_RECRUITING": "Not Yet Recruiting",
    "TERMINATED": "Terminated",
    "WITHDRAWN": "Withdrawn",
    "SUSPENDED": "Suspended",
}

_PHASE_MAP = {
    "PHASE1": "Phase I",
    "EARLY_PHASE1": "Phase I",
    "PHASE2": "Phase II",
    "PHASE3": "Phase III",
    "PHASE4": "Phase IV",
    "NA": "Observational",
}

_EMPTY_COLUMNS = [
    "id", "title", "hospital", "state", "phase", "status",
    "sponsor", "start", "end", "participants", "condition",
]


def _map_study(study: dict) -> dict:
    proto = study.get("protocolSection", {})
    ident = proto.get("identificationModule", {})
    status_mod = proto.get("statusModule", {})
    design = proto.get("designModule", {})
    sponsors = proto.get("sponsorCollaboratorsModule", {})
    conditions = proto.get("conditionsModule", {})
    locations_mod = proto.get("contactsLocationsModule", {})

    locations = locations_mod.get("locations", [])
    first_loc = locations[0] if locations else {}

    raw_status = status_mod.get("overallStatus", "")
    raw_phases = design.get("phases", ["NA"])
    raw_phase = raw_phases[0] if raw_phases else "NA"

    return {
        "id": ident.get("nctId", "N/A"),
        "title": ident.get("briefTitle", "N/A"),
        "hospital": first_loc.get("facility", "N/A"),
        "state": first_loc.get("state", "N/A"),
        "phase": _PHASE_MAP.get(raw_phase, raw_phase.replace("_", " ").title()),
        "status": _STATUS_MAP.get(raw_status, raw_status.replace("_", " ").title()),
        "sponsor": sponsors.get("leadSponsor", {}).get("name", "N/A"),
        "start": status_mod.get("startDateStruct", {}).get("date", "N/A"),
        "end": status_mod.get("primaryCompletionDateStruct", {}).get("date", "N/A"),
        "participants": design.get("enrollmentInfo", {}).get("count", 0) or 0,
        "condition": (conditions.get("conditions") or ["N/A"])[0],
    }


@st.cache_data(ttl=3600)
def fetch_trials() -> pd.DataFrame:
    try:
        response = requests.get(
            _API_URL,
            params={"query.locn": "India", "pageSize": _PAGE_SIZE},
            timeout=15,
        )
        response.raise_for_status()
        studies = response.json().get("studies", [])
        rows = [_map_study(s) for s in studies]
        return pd.DataFrame(rows, columns=_EMPTY_COLUMNS)
    except Exception:
        return pd.DataFrame(columns=_EMPTY_COLUMNS)
