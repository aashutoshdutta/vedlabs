## ADDED Requirements

### Requirement: Fetch India trials from ClinicalTrials.gov API
The system SHALL fetch clinical trial data from `https://clinicaltrials.gov/api/v2/studies` with query parameters `query.locn=India` and `pageSize=100`, returning results as a pandas DataFrame matching the existing TRIALS schema (`id`, `title`, `hospital`, `state`, `phase`, `status`, `sponsor`, `start`, `end`, `participants`, `condition`).

#### Scenario: Successful fetch returns populated DataFrame
- **WHEN** the ClinicalTrials.gov API responds with a 200 status and study records
- **THEN** the system SHALL return a non-empty pandas DataFrame with all required schema columns present

#### Scenario: Missing fields fall back gracefully
- **WHEN** a study record is missing one or more expected JSON fields
- **THEN** the system SHALL populate missing string fields with `"N/A"` and missing numeric fields with `0`, without raising an exception

### Requirement: Normalise status and phase values
The system SHALL normalise ClinicalTrials.gov uppercase enum values to title-case display strings so that existing view badge logic and filter logic require no changes.

#### Scenario: Status normalisation
- **WHEN** the API returns `overallStatus` values such as `RECRUITING`, `ACTIVE_NOT_RECRUITING`, or `COMPLETED`
- **THEN** the system SHALL map them to `"Recruiting"`, `"Active"`, and `"Completed"` respectively

#### Scenario: Phase normalisation
- **WHEN** the API returns phase values such as `PHASE1`, `PHASE2`, `PHASE3`, or `NA`
- **THEN** the system SHALL map them to `"Phase I"`, `"Phase II"`, `"Phase III"`, and `"Observational"` respectively

### Requirement: Cache fetched data for the session
The system SHALL cache the fetched DataFrame using Streamlit's `@st.cache_data` decorator with a TTL of 3600 seconds so that the API is called at most once per hour per session.

#### Scenario: Cache prevents duplicate API calls
- **WHEN** multiple Streamlit views call `fetch_trials()` within the same session
- **THEN** the system SHALL return the cached DataFrame without making additional HTTP requests

### Requirement: Handle API errors gracefully
The system SHALL catch network errors, HTTP error status codes, and JSON parse failures, and return an empty DataFrame rather than raising an uncaught exception.

#### Scenario: API unreachable
- **WHEN** the ClinicalTrials.gov API is unreachable or returns a non-200 status
- **THEN** the system SHALL return an empty DataFrame with the correct schema columns

#### Scenario: App renders error state on empty data
- **WHEN** `fetch_trials()` returns an empty DataFrame
- **THEN** each view SHALL display a user-facing warning message instead of rendering empty charts or tables

### Requirement: Show loading indicator during fetch
The system SHALL display a Streamlit spinner with a descriptive message while the API call is in progress on first load.

#### Scenario: Spinner appears before data is ready
- **WHEN** the cache is cold and `fetch_trials()` is executing
- **THEN** the system SHALL show a spinner reading "Fetching live trials from ClinicalTrials.gov…"
- **THEN** the spinner SHALL disappear once data is loaded
