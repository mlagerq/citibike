## Purpose
Collect and analyze the status of NYC Citi Bike stations over the course of a month in June-July 2026. Primarily focused on vehicle and dock availability.

## Data Source

Real-time data is pulled every 5 minutes from gbfs: https://gbfs.lyft.com/gbfs/2.3/bkn/en/station_status.json.

Source data spec available on GitHub: https://github.com/MobilityData/gbfs/blob/v2.3/gbfs.md#station_statusjson.

## File structure
`citibike.duckdb` - local copy of the full dataset as most recently synced (not in git)

`explore.ipynb` - jupyter notebook for querying the dataset

`collect.py` - local copy of data collection script, see below for more info

`station_information.csv` - static station metadata (name, location, capacity); pulled once at the start and once at the end of data collection by running `fetch_station_info.py`

`fetch_station_info.py` - script to pull station metadata from the GBFS API and save to `station_information.csv`

## Data collection (VM)

The script that collects data is running on a Vultr VPS. The live copy of the script is at `/opt/citibike/collect.py` on that machine — `collect.py` in this repo is a local copy for reference.

The script runs every 5 minutes via cron. 