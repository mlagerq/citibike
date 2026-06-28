## Purpose
Collect and analyze the status of NYC Citi Bike stations over the course of a month in Summer 2026. Primarily focused on vehicle and dock availability.

## Data Source

Real-time data is pulled every 5 minutes from gbfs: https://gbfs.lyft.com/gbfs/2.3/bkn/en/station_status.json.

Source data spec available on GitHub: https://github.com/MobilityData/gbfs/blob/v2.3/gbfs.md#station_statusjson.


## Common Commands

To activate venv:
```
source "/Users/megan/Documents/Code Projects/citibike-tracker/.venv/bin/activate"
```

To fetch data from VM: 
```
rsync -avz root@108.61.89.212:/opt/citibike/citibike.duckdb "/Users/megan/Documents/Code Projects/citibike-tracker/citibike.duckdb"
```

## File structure
`citibike.duckdb` - local copy of the full dataset as most recently synced (not in git)

`explore.ipynb` - jupyter notebook for querying the dataset

`collect.py` - local copy of data collection script, see below for more info

`station_information.csv` - static station metadata (name, location, capacity); pulled once at the start and once at the end of data collection by running `fetch_station_info.py`

`fetch_station_info.py` - script to pull station metadata from the GBFS API and save to `station_information.csv`

## Data collection (VM)

The script that collects data is running on a Vultr VPS at 108.61.89.212. The live copy of the script is at `/opt/citibike/collect.py` on that machine — `collect.py` in this repo is a local copy for reference.

The script runs every 5 minutes via cron. To view or edit the cron schedule:

```
ssh root@108.61.89.212
crontab -e
```

To edit the collection script on the VM:

```
ssh root@108.61.89.212
nano /opt/citibike/collect.py
```

To check recent collection logs:

```
ssh root@108.61.89.212
tail -f /opt/citibike/collect.log
```

After editing collect.py on the VM, sync a fresh copy to this repo:

```
rsync -avz root@108.61.89.212:/opt/citibike/collect.py "/Users/megan/Documents/Code Projects/citibike-tracker/"
```