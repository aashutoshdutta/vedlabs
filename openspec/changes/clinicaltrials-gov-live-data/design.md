## Context

VedLabs is a Streamlit app with a multi-file structure: `data/` for data access, `views/` for page modules, and `app.py` as the entry point. All views import a `TRIALS` pandas DataFrame and a `HOSPITALS` dict from `data/sample_data.py`. The ClinicalTrials.gov v2 API (`https://clinicaltrials.gov/api/v2/studies`) is a public REST API returning JSON — no auth required.

The existing TRIALS schema consumed by views:
```
id, title, hospital, state, phase, status, sponsor, start, end, participants, condition
```

## Goals / Non-Goals

**Goals:**
- Fetch real India-filtered studies from the ClinicalTrials.gov v2 API
- Map API response fields to the existing TRIALS DataFrame schema with no view changes
- Cache results in Streamlit so the API is only called once per session
- Show a loading spinner during fetch and a clear error message on failure
- Keep HOSPITALS as static data (no equivalent public API)

**Non-Goals:**
- Pagination beyond a single configurable page size (keep it simple for now)
- Authentication or premium API tiers
- Storing or persisting API data locally
- Changing any view logic or UI components

## Decisions

### 1. Use `requests` inside `@st.cache_data` — not a background thread

**Decision:** Call the API synchronously inside a `@st.cache_data(ttl=3600)` function in `data/api_client.py`. Streamlit runs this once and serves cached results for the rest of the session (1 hour TTL).

**Alternatives considered:**
- `httpx` async: Adds complexity and a new dep; overkill for a single blocking call at startup.
- Background thread with `st.session_state`: Hard to coordinate with Streamlit's rerun model.

### 2. Field mapping strategy — explicit dict, no ORM

**Decision:** Write an explicit `_map_study(study: dict) -> dict` function that pulls specific JSON paths from the nested ClinicalTrials.gov response and returns a flat row matching the TRIALS schema.

Key mappings:
| TRIALS field | ClinicalTrials.gov JSON path |
|---|---|
| `id` | `protocolSection.identificationModule.nctId` |
| `title` | `protocolSection.identificationModule.briefTitle` |
| `hospital` | `protocolSection.contactsLocationsModule.locations[0].facility` |
| `state` | `protocolSection.contactsLocationsModule.locations[0].state` |
| `phase` | `protocolSection.designModule.phases[0]` (normalised) |
| `status` | `protocolSection.statusModule.overallStatus` (normalised) |
| `sponsor` | `protocolSection.sponsorCollaboratorsModule.leadSponsor.name` |
| `start` | `protocolSection.statusModule.startDateStruct.date` |
| `end` | `protocolSection.statusModule.primaryCompletionDateStruct.date` |
| `participants` | `protocolSection.designModule.enrollmentInfo.count` |
| `condition` | `protocolSection.conditionsModule.conditions[0]` |

Missing fields fall back to `"N/A"` or `0` to keep the DataFrame well-formed.

### 3. Status/phase normalisation

ClinicalTrials.gov uses uppercase values (`RECRUITING`, `PHASE3`). Normalise to title-case on read (`"Recruiting"`, `"Phase III"`) so badge CSS classes and filter logic require no changes.

### 4. India filter via query param — not client-side

**Decision:** Pass `query.locn=India` and `pageSize=100` as API query params so filtering happens server-side.

## Risks / Trade-offs

- **API downtime** → Show cached data if available; otherwise show an error banner with a retry button. Do not crash the app.
- **Schema drift** — ClinicalTrials.gov may rename JSON fields in future API versions → Mitigated by the explicit mapping function; failures surface as `"N/A"` values rather than exceptions.
- **Cold-start latency** — First load fetches up to 100 studies; typical response is <2s on a good connection → Streamlit spinner covers this.
- **pageSize=100 cap** — The API supports up to 1000 per page; starting at 100 keeps initial load fast. Can be raised later.

## Migration Plan

1. Add `data/api_client.py` with `fetch_trials()` returning a DataFrame
2. Update `data/sample_data.py` to remove TRIALS; keep HOSPITALS
3. Update each view to call `fetch_trials()` instead of importing TRIALS directly
4. Test locally; if API is unreachable, fallback renders error state
5. No deployment infra changes — Streamlit Cloud / local run works as-is
