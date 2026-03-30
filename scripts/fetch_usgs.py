import json
from datetime import datetime, timedelta
from pathlib import Path

import duckdb
import pandas as pd
import requests

DB_FILE = Path(__file__).resolve().parent.parent / "data" / "usgs.duckdb"
USGS_SITES = [
    "07055660",  # Ponca
    "06893390",  # Indian Creek
    "07067000",  # Current - Van Buren
    "07064533",  # Current - Akers
    "07071500",  # Eleven Point
    "07065495",  # Alley Spring
    "07065200",  # Jack's Fork
]
# Parameter 00065 = gage height (feet)
API_BASE = "https://waterservices.usgs.gov/nwis/iv/"


def fetch_usgs_json() -> dict:
    start = (datetime.utcnow() - timedelta(days=90)).date().isoformat()
    params = {
        "sites": ",".join(USGS_SITES),
        "parameterCd": "00065",
        "format": "json",
        "siteStatus": "all",
        "startDT": start,
    }
    resp = requests.get(API_BASE, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def parse_timeseries(payload: dict) -> pd.DataFrame:
    rows = []
    for series in payload.get("value", {}).get("timeSeries", []):
        site_info = series.get("sourceInfo", {})
        site_codes = site_info.get("siteCode", [])
        site_no = site_codes[0].get("value") if site_codes else None
        site_name = site_info.get("siteName")
        tz = None
        if site_info.get("timeZoneInfo", {}).get("defaultTimeZone"):
            tz = site_info["timeZoneInfo"]["defaultTimeZone"].get("zoneAbbreviation")

        for reading in series.get("values", []):
            qualifiers = reading.get("qualifiers") or []
            qualifier = qualifiers[0] if qualifiers else None
            for v in reading.get("value", []):
                ts = pd.to_datetime(v.get("dateTime"), utc=True)
                rows.append(
                    {
                        "site_no": site_no,
                        "site_name": site_name,
                        "observed_at": ts.tz_convert("UTC").tz_localize(None),
                        "gage_height_ft": float(v.get("value")) if v.get("value") else None,
                        "qualifier": qualifier,
                        "usgs_timezone": tz,
                    }
                )
    if not rows:
        return pd.DataFrame(columns=["site_no", "site_name", "observed_at", "gage_height_ft", "qualifier", "usgs_timezone"])
    df = pd.DataFrame(rows)
    df = df.dropna(subset=["gage_height_ft", "observed_at", "site_no"])
    # Ensure ordering and uniqueness
    df = df.sort_values("observed_at").drop_duplicates(subset=["site_no", "observed_at"], keep="last")
    return df


def write_duckdb(df: pd.DataFrame) -> None:
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(DB_FILE.as_posix())
    con.register("water_levels_df", df)
    con.execute(
        """
        create or replace table water_levels as
        select * from water_levels_df
        """
    )
    con.close()


def main():
    print("Fetching USGS gage height data...")
    payload = fetch_usgs_json()
    df = parse_timeseries(payload)
    if df.empty:
        raise SystemExit("No data returned from USGS API")
    write_duckdb(df)
    print(f"Wrote {len(df)} rows to {DB_FILE}")


if __name__ == "__main__":
    main()
