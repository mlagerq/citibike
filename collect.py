#!/opt/citibike/.venv/bin/python3
import requests
import duckdb
from datetime import datetime, timezone

DB_PATH = "/opt/citibike/citibike.duckdb"
URL = "https://gbfs.lyft.com/gbfs/2.3/bkn/en/station_status.json"

def main():
    r = requests.get(URL, timeout=30)
    r.raise_for_status()
    data = r.json()

    fetched_at = datetime.fromtimestamp(data["last_updated"], tz=timezone.utc)
    stations = data["data"]["stations"]

    con = duckdb.connect(DB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS station_status (
            fetched_at        TIMESTAMPTZ,
            station_id        VARCHAR,
            num_bikes_available   INTEGER,
            num_bikes_disabled    INTEGER,
            num_docks_available   INTEGER,
            num_docks_disabled    INTEGER,
            is_installed      BOOLEAN,
            is_renting        BOOLEAN,
            is_returning      BOOLEAN,
            last_reported     INTEGER,
            num_ebikes_available  INTEGER,
            vehicle_type_1_count  INTEGER,
            vehicle_type_2_count  INTEGER
        )
    """)

    rows = []
    for s in stations:
        vt = {v["vehicle_type_id"]: v["count"] for v in s.get("vehicle_types_available", [])}
        rows.append((
            fetched_at,
            s["station_id"],
            s["num_bikes_available"],
            s["num_bikes_disabled"],
            s["num_docks_available"],
            s["num_docks_disabled"],
            bool(s["is_installed"]),
            bool(s["is_renting"]),
            bool(s["is_returning"]),
            s["last_reported"],
            s["num_ebikes_available"],
            vt.get("1", 0),
            vt.get("2", 0),
        ))

    con.executemany(
        "INSERT INTO station_status VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        rows
    )
    con.close()
    print(f"Inserted {len(rows)} rows at {fetched_at}")

if __name__ == "__main__":
    main()
