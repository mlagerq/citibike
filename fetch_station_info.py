import urllib.request, json, csv
from shapely.geometry import Point, shape
from uszipcode import SearchEngine

with urllib.request.urlopen("https://gbfs.lyft.com/gbfs/2.3/bkn/en/station_information.json") as r:
    stations = json.load(r)["data"]["stations"]

# Load NY + NJ zip code boundaries for accurate point-in-polygon zip lookup
print("Loading zip code boundaries...")
zip_polygons = []
for state_url in [
    "https://raw.githubusercontent.com/OpenDataDE/State-zip-code-GeoJSON/master/ny_new_york_zip_codes_geo.min.json",
    "https://raw.githubusercontent.com/OpenDataDE/State-zip-code-GeoJSON/master/nj_new_jersey_zip_codes_geo.min.json",
]:
    with urllib.request.urlopen(state_url) as r:
        geojson = json.load(r)
    zip_polygons += [(f["properties"]["ZCTA5CE10"], shape(f["geometry"])) for f in geojson["features"]]

def get_zipcode(lat, lon):
    pt = Point(lon, lat)
    for zipcode, polygon in zip_polygons:
        if polygon.contains(pt):
            return int(zipcode)
    return None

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

# Keep uszipcode only for borough lookup (county name)
search = SearchEngine()

def get_borough(lat, lon, region_id=None):
    results = search.by_coordinates(lat, lon, radius=2.0, returns=1)
    if not results:
        return None
    z = results[0]
    if z.state == "NJ":
        return REGION_TO_BOROUGH.get(str(region_id), z.major_city)
    return COUNTY_TO_BOROUGH.get(z.county, z.major_city)

fields = ["station_id", "name", "short_name", "lat", "lon", "region_id", "capacity", "zipcode", "borough"]

print("Processing stations...")
with open("station_information.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
    w.writeheader()
    for station in stations:
        lat, lon = station.get("lat"), station.get("lon")
        if lat and lon:
            station["zipcode"] = get_zipcode(lat, lon)
            station["borough"] = get_borough(lat, lon, station.get("region_id"))
        else:
            station["zipcode"] = None
            station["borough"] = None
        w.writerow(station)

print(f"Saved {len(stations)} stations to station_information.csv")
