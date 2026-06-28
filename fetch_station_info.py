import urllib.request, json, csv

with urllib.request.urlopen("https://gbfs.lyft.com/gbfs/2.3/bkn/en/station_information.json") as r:
    stations = json.load(r)["data"]["stations"]

fields = ["station_id", "name", "short_name", "lat", "lon", "region_id", "capacity"]

with open("station_information.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    w.writerows(stations)

print(f"Saved {len(stations)} stations to station_information.csv")
