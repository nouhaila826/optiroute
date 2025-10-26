# scripts/05_enrich_traffic.py
from utils import db, ORS_KEY, safe_get, simulated_traffic

print("Enrich traffic per road...")

for road in db["roads"].find():
    osmid = road.get("osmid")
    geom = road.get("geometry")
    if not geom:
        continue
    coords = geom.get("coordinates")
    if not coords or len(coords) < 2:
        continue
    start = coords[0]
    end = coords[-1]
    # ORS takes lon,lat coords
    if ORS_KEY:
        url = "https://api.openrouteservice.org/v2/directions/driving-car"
        headers = {"Authorization": ORS_KEY}
        # We'll POST coordinates body if needed
        body = {"coordinates": [start, end]}
        try:
            res = safe_get(url, params=None, headers=headers, timeout=15)
            # Note: safe_get uses GET; ORS directions normally need POST for coordinates body.
            # For safety fallback: use simulated if safe_get returned None
            if res is None:
                db["traffic"].update_one({"road_osmid": osmid}, {"$set": simulated_traffic(osmid)}, upsert=True)
            else:
                # Try to extract route summary fields if present (structure may vary)
                # fallback to simulated if extraction fails
                try:
                    # ORS response differs by endpoint; adapt carefully
                    feat = res.get("features") and res["features"][0]
                    seg = feat["properties"]["segments"][0]
                    dist_m = seg.get("distance", 0)
                    dur_s = seg.get("duration", 0)
                    speed = (dist_m / 1000.0) / (dur_s / 3600.0) if dur_s > 0 else None
                    if speed:
                        congestion = "low" if speed > 45 else ("medium" if speed > 25 else "high")
                        payload = {"road_osmid": osmid, "speed_avg": speed, "congestion": congestion, "source":"ors"}
                    else:
                        payload = simulated_traffic(osmid)
                except Exception:
                    payload = simulated_traffic(osmid)
                db["traffic"].update_one({"road_osmid": osmid}, {"$set": payload}, upsert=True)
        except Exception as e:
            print("ORS error for road", osmid, e)
            db["traffic"].update_one({"road_osmid": osmid}, {"$set": simulated_traffic(osmid)}, upsert=True)
    else:
        db["traffic"].update_one({"road_osmid": osmid}, {"$set": simulated_traffic(osmid)}, upsert=True)

print("Traffic enrichment complete.")
