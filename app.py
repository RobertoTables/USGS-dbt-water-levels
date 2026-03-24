import duckdb
import pandas as pd
import streamlit as st

DB_FILE = "data/usgs.duckdb"
QUERY = """
with data as (
  select
    site_no,
    site_name,
    -- normalize to plain timestamp for consistent comparisons
    cast(observed_at as timestamp) as observed_at,
    cast(gage_height_ft as double) as gage_height_ft,
    qualifier,
    usgs_timezone
  from main.water_levels
)
select *
from data
where observed_at >= cast(now() as timestamp) - interval '90 days'
  and gage_height_ft > -1000
  and gage_height_ft < 1000
order by observed_at
"""

st.set_page_config(page_title="USGS Water Levels", layout="wide")
st.title("USGS Water Levels - Last 90 Days")
st.caption("Monitoring locations: 07055660, 06893390 (gage height in feet)")

try:
    con = duckdb.connect(DB_FILE, read_only=True)
    df = con.execute(QUERY).df()
    con.close()
except Exception as exc:
    st.error(f"Could not read DuckDB file at {DB_FILE}: {exc}")
    st.stop()

if df.empty:
    st.warning("No data available. Run python scripts/fetch_usgs.py first.")
    st.stop()

st.vega_lite_chart(
    df,
    {
        "mark": {"type": "line"},
        "encoding": {
            "x": {"field": "observed_at", "type": "temporal", "title": "Date/time (UTC)"},
            "y": {"field": "gage_height_ft", "type": "quantitative", "title": "Gage height (ft)"},
            "color": {"field": "site_name", "type": "nominal", "title": "Site"},
            "tooltip": [
                {"field": "site_no", "type": "nominal"},
                {"field": "site_name", "type": "nominal"},
                {"field": "observed_at", "type": "temporal"},
                {"field": "gage_height_ft", "type": "quantitative"},
                {"field": "qualifier", "type": "nominal"},
            ],
        },
    },
    use_container_width=True,
)

st.subheader("Latest readings")
latest = df.sort_values("observed_at").groupby("site_no").tail(1)
st.table(latest[["site_no", "site_name", "observed_at", "gage_height_ft", "qualifier"]])

with st.expander("Raw rows (last 7 days)"):
    st.dataframe(df, use_container_width=True)
