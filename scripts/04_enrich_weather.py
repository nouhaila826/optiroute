# scripts/04_enrich_weather.py
from utils import db, WEATHER_KEY, safe_get, simulated_weather
from tqdm import tqdm

def key_from_coords(lat, lon, prec=4):
    return f"{round(lat,prec)}_{round(lon,prec)}"

entities = list(db["clients"].find()) + list(db["drivers"].find())
print("Enriching weather for", len(entities), "entities")

for ent in tqdm(entities):
    lat = ent.get("latitude")
    lon = ent.get("longitude")
    if lat is None or lon is None:
        continue
    key = key_from_coords(lat, lon)
    if WEATHER_KEY:
        url = "http://api.openweathermap.org/data/2.5/weather"
        params = {"lat": lat, "lon": lon, "units":"metric", "appid": WEATHER_KEY}
        r = safe_get(url, params=params)
        if r:
            payload = {"_id": key, "source":"openweather", "coords":[lat,lon], "data": r}
            db["weather"].update_one({"_id": key}, {"$set": payload}, upsert=True)
            continue
    # fallback
    db["weather"].update_one({"_id": key}, {"$set": simulated_weather(lat, lon)}, upsert=True)
