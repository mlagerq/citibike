import urllib.request, json, csv
from uszipcode import SearchEngine

with urllib.request.urlopen("https://gbfs.lyft.com/gbfs/2.3/bkn/en/station_information.json") as r:
    stations = json.load(r)["data"]["stations"]

COUNTY_TO_BOROUGH = {
    "New York County": "Manhattan",
    "Kings County": "Brooklyn",
    "Queens County": "Queens",
    "Bronx County": "Bronx",
    "Richmond County": "Staten Island",
}

REGION_TO_BOROUGH = {
    "70": "Jersey City",
    "311": "Hoboken",
}

search = SearchEngine()

def get_zip_and_borough(lat, lon, region_id=None):
    results = search.by_coordinates(lat, lon, radius=2.0, returns=1)
    if not results:
        return None, None
    z = results[0]
    if z.state == "NJ":
        borough = REGION_TO_BOROUGH.get(str(region_id), z.major_city)
    else:
        borough = COUNTY_TO_BOROUGH.get(z.county, z.major_city)
    return int(z.zipcode) if z.zipcode else None, borough

fields = ["station_id", "name", "short_name", "lat", "lon", "region_id", "capacity", "zipcode", "borough"]

with open("station_information.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    for station in stations:
        lat, lon = station.get("lat"), station.get("lon")
        station["zipcode"], station["borough"] = get_zip_and_borough(lat, lon, station.get("region_id")) if lat and lon else (None, None)
        w.writerow(station)

print(f"Saved {len(stations)} stations to station_information.csv")
