# scripts/06_verify_summary.py
from utils import db

print("Collections and counts:")
for c in db.list_collection_names():
    print(f" - {c}: {db[c].count_documents({})}")

# coherence orders -> clients
client_ids = set(d.get("client_id") for d in db["clients"].find())
invalid_orders = []
for o in db["orders"].find():
    if o.get("client_id") not in client_ids:
        invalid_orders.append(o)

print("Orders without valid client:", len(invalid_orders))
if invalid_orders:
    print("Sample invalid order:", invalid_orders[:3])

# traffic coverage for primary
primary_total = db["roads"].count_documents({"highway": {"$in": ["primary","secondary","trunk","motorway"]}})
# get distinct road_osmid from traffic in small DB implementations this may not be efficient
traffic_osmids = set()
for t in db["traffic"].find():
    road_osmid = t.get("road_osmid") or (t.get("data") and t["data"].get("road_osmid"))
    if road_osmid:
        traffic_osmids.add(road_osmid)
primary_measured = 0
if primary_total > 0:
    for r in db["roads"].find({"highway": {"$in": ["primary","secondary","trunk","motorway"]}}):
        if r.get("osmid") in traffic_osmids:
            primary_measured += 1
    coverage = primary_measured / primary_total * 100
else:
    coverage = 0.0

print(f"Primary roads measured: {primary_measured}/{primary_total} ({coverage:.2f}%)")
print("Done.")
