## 1. API Client Module

- [x] 1.1 Create `data/api_client.py` with a `_map_study(study: dict) -> dict` function that maps ClinicalTrials.gov JSON fields to the TRIALS schema
- [x] 1.2 Add status normalisation map (`RECRUITING` → `"Recruiting"`, `ACTIVE_NOT_RECRUITING` → `"Active"`, `COMPLETED` → `"Completed"`)
- [x] 1.3 Add phase normalisation map (`PHASE1` → `"Phase I"`, `PHASE2` → `"Phase II"`, `PHASE3` → `"Phase III"`, `NA` → `"Observational"`)
- [x] 1.4 Implement `fetch_trials() -> pd.DataFrame` decorated with `@st.cache_data(ttl=3600)` that calls the API with `query.locn=India&pageSize=100` and returns a mapped DataFrame
- [x] 1.5 Add error handling: catch `requests.RequestException` and JSON errors, return empty DataFrame with correct columns on failure

## 2. Data Layer Cleanup

- [x] 2.1 Remove the `TRIALS` DataFrame from `data/sample_data.py`, keeping only `HOSPITALS`

## 3. View Updates

- [x] 3.1 Update `views/home.py` to call `fetch_trials()` instead of importing `TRIALS`, wrap in spinner, show warning if DataFrame is empty
- [x] 3.2 Update `views/trials.py` to call `fetch_trials()` instead of importing `TRIALS`, show warning if empty
- [x] 3.3 Update `views/hospitals.py` to call `fetch_trials()` instead of importing `TRIALS`
- [x] 3.4 Update `views/analytics.py` to call `fetch_trials()` instead of importing `TRIALS`, show warning if empty

## 4. Verification

- [x] 4.1 Run the app with `streamlit run app.py` and confirm the Home page loads live trial data with the spinner visible on first load
- [x] 4.2 Confirm the Trials Explorer filters work against live data
- [x] 4.3 Confirm Analytics charts render with real data
- [x] 4.4 Simulate an API failure (disconnect network or mock a bad URL) and confirm a warning message appears instead of a crash
