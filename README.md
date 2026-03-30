When asked to serve the duckdb ui up on localhost run:

# from venv/wsl
duckdb /mnt/c/projects/Codex/USGS-dbt-water-levels/data/usgs.duckdb -ui

duckdb --readonly /mnt/c/projects/Codex/USGS-dbt-water-levels/data/usgs.duckdb -ui

dbt run --models water_levels_clean water_levels_last_7


# Just got back? in VENV run the following to update data and models and run the app.
python scripts/fetch_usgs.py
dbt run --models water_levels_clean water_levels_last_*
streamlit run app.py