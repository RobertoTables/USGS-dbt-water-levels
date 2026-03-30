import duckdb
import pandas as pd
import streamlit as st

DB_FILE = "data/usgs.duckdb"
RANGES = [(7, "Last 7 days"), (14, "Last 14 days"), (30, "Last 30 days"), (60, "Last 60 days"), (90, "Last 90 days")]
TABLE_BY_RANGE = {7: "water_levels_last_7", 14: "water_levels_last_14", 30: "water_levels_last_30", 60: "water_levels_last_60", 90: "water_levels_last_90"}
SITE_LABELS = {
    "07055660": "Ponca",
    "06893390": "Indian Creek",
    "07067000": "Current - Van Buren",
    "07064533": "Current - Akers",
    "07071500": "Eleven Point",
    "07065495": "Alley Spring",
    "07065200": "Jack's Fork",
}


def load_range(days: int, site_no: str) -> pd.DataFrame:
    table = TABLE_BY_RANGE[days]
    query = f"""
    select
      site_no,
      site_name,
      cast(observed_at as timestamp) as observed_at,
      cast(gage_height_ft as double) as gage_height_ft,
      qualifier,
      usgs_timezone
    from main.{table}
    where site_no = ?
    order by observed_at
    """
    with duckdb.connect(DB_FILE, read_only=True) as con:
        return con.execute(query, [site_no]).df()


st.set_page_config(page_title="USGS Water Levels", layout="wide")
st.title("USGS Water Levels")
st.caption("Monitoring locations with clean gage height data (|height| < 1000 ft)")

range_tabs = st.tabs([label for _, label in RANGES])

for range_tab, (days, range_label) in zip(range_tabs, RANGES):
    with range_tab:
        st.subheader(range_label)
        site_tabs = st.tabs(list(SITE_LABELS.values()))
        for site_tab, (site_no, site_label) in zip(site_tabs, SITE_LABELS.items()):
            with site_tab:
                st.caption(f"Site: {site_label} ({site_no})")
                try:
                    df = load_range(days, site_no)
                except Exception as exc:
                    st.error(f"Could not read DuckDB file at {DB_FILE}: {exc}")
                    continue

                if df.empty:
                    st.warning("No data available. Run python scripts/fetch_usgs.py and dbt run first.")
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

                with st.expander(f"Raw rows ({range_label})"):
                    st.dataframe(df, use_container_width=True)
