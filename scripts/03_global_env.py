# scripts/03_global_env.py
import time
from utils import db, WEATHER_KEY, ORS_KEY, simulated_weather, simulated_traffic, safe_get

CITY_CENTER_LAT, CITY_CENTER_LON = 33.25, -8.50

# weather - using OpenWeatherMap as example if key provided
if WEATHER_KEY:
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {"lat": CITY_CENTER_LAT, "lon": CITY_CENTER_LON, "units":"metric", "appid": WEATHER_KEY}
    r = safe_get(url, params=params)
    if r:
        db["weather"].replace_one({"scope":"city_center"}, {"scope":"city_center", "data": r, "fetched_at": time.time()}, upsert=True)
        print("Global weather from API saved")
    else:
        db["weather"].replace_one({"scope":"city_center"}, {"scope":"city_center", "data": simulated_weather(CITY_CENTER_LAT, CITY_CENTER_LON)}, upsert=True)
        print("Weather API failed -> inserted simulated")
else:
    db["weather"].replace_one({"scope":"city_center"}, {"scope":"city_center", "data": simulated_weather(CITY_CENTER_LAT, CITY_CENTER_LON)}, upsert=True)
    print("No WEATHER_KEY -> inserted simulated weather")

# traffic: simple sample route using ORS if available
if ORS_KEY:
    url = "https://api.openrouteservice.org/v2/directions/driving-car"
    headers = {"Authorization": ORS_KEY}
    params = {"start": f"{CITY_CENTER_LON},{CITY_CENTER_LAT}", "end": f"{CITY_CENTER_LON+0.01},{CITY_CENTER_LAT+0.01}"}
    r = safe_get(url, params=params, headers=headers)
    if r:
        db["traffic"].replace_one({"scope":"city_center_route"}, {"scope":"city_center_route","data":r,"fetched_at":time.time()}, upsert=True)
        print("Global traffic from ORS saved")
    else:
        db["traffic"].replace_one({"scope":"city_center_route"}, {"scope":"city_center_route","data":simulated_traffic("center")}, upsert=True)
        print("ORS failed -> inserted simulated traffic")
else:
    db["traffic"].replace_one({"scope":"city_center_route"}, {"scope":"city_center_route","data":simulated_traffic("center")}, upsert=True)
    print("No ORS_KEY -> inserted simulated traffic")
