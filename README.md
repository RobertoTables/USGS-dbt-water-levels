When asked to serve the duckdb ui up on localhost run:

# from WSL
duckdb /mnt/c/projects/Codex/USGS-dbt-water-levels/data/usgs.duckdb -ui

duckdb --readonly /mnt/c/projects/Codex/USGS-dbt-water-levels/data/usgs.duckdb -ui

dbt run --models water_levels_clean water_levels_last_7

streamlit run app.py