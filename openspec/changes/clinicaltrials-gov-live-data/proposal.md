## Why

VedLabs currently displays hardcoded sample data (10 trials), making it a static demo rather than a useful product. Replacing it with live data from the ClinicalTrials.gov public API (v2) gives users access to thousands of real India-based trials and makes the platform genuinely valuable.

## What Changes

- Remove `data/sample_data.py` hardcoded TRIALS and HOSPITALS DataFrames
- Add a `data/api_client.py` module that fetches studies from `https://clinicaltrials.gov/api/v2/studies`
- Filter results to India-based trials (`countryList=India`)
- Map ClinicalTrials.gov JSON fields to the existing TRIALS DataFrame schema used across all views
- Add Streamlit caching (`@st.cache_data`) to avoid re-fetching on every interaction
- Add loading spinners and user-facing error messages for API failures
- Keep HOSPITALS dict as static reference data (no public API for this)

## Capabilities

### New Capabilities
- `clinicaltrials-api-client`: Fetches, parses, and caches live study data from the ClinicalTrials.gov v2 API, mapping response fields to the app's internal DataFrame schema

### Modified Capabilities
- (none — existing view logic remains unchanged; only the data source changes)

## Impact

- **data/sample_data.py**: Removed or reduced to HOSPITALS only
- **data/api_client.py**: New file — HTTP fetch, JSON parse, field mapping, caching
- **app.py / views/**: No logic changes; data is injected at the same schema
- **requirements.txt**: `requests` already present via streamlit; no new deps
- **views/home.py**: Preview table now shows live data
- **views/trials.py**: Explorer now filters live data
- **views/analytics.py**: Charts reflect real trial distribution
