# Runbook: USGS Water Levels (DuckDB + dbt + Streamlit)

## One-time setup
1. `python -m venv .venv`
2. `.\.venv\Scripts\Activate.ps1`
3. `pip install -r requirements.txt`

## Refresh data
1. `python scripts/fetch_usgs.py`
   - Pulls last 7 days of gage height (ft) for sites 07055660 and 06893390 into `data/usgs.duckdb`.

## Build dbt models (optional, keeps views current)
1. `$env:DBT_PROFILES_DIR = (Get-Location)`
2. `dbt run`

## Run the local web app
1. `streamlit run app.py`
   - Opens at http://localhost:8501 (keep terminal open; Ctrl+C to stop).

Tip: You can ask Chat to run these steps for you in this repo; just say “run the tasks in tasks.md”.
