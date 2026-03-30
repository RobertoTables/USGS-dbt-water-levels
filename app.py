import duckdb
import pandas as pd
import streamlit as st

DB_FILE = "data/usgs.duckdb"


def load_range(days: int) -> pd.DataFrame:
    query = f"""
    select
      site_no,
      site_name,
      cast(observed_at as timestamp) as observed_at,
      cast(gage_height_ft as double) as gage_height_ft,
      qualifier,
      usgs_timezone
    from main.water_levels_clean
    where observed_at >= cast(now() as timestamp) - interval '{days} days'
    order by observed_at
    """
    with duckdb.connect(DB_FILE, read_only=True) as con:
        return con.execute(query).df()


st.set_page_config(page_title="USGS Water Levels", layout="wide")
st.title("USGS Water Levels")
st.caption("Monitoring locations: 07055660, 06893390 (gage height in feet)")

ranges = [(7, "Last 7 days"), (14, "Last 14 days"), (30, "Last 30 days"), (60, "Last 60 days"), (90, "Last 90 days")]
tabs = st.tabs([label for _, label in ranges])

for tab, (days, label) in zip(tabs, ranges):
    with tab:
        try:
            df = load_range(days)
        except Exception as exc:
            st.error(f"Could not read DuckDB file at {DB_FILE}: {exc}")
            continue

        if df.empty:
            st.warning("No data available. Run python scripts/fetch_usgs.py first.")
            continue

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

        with st.expander(f"Raw rows ({label})"):
            st.dataframe(df, use_container_width=True)
