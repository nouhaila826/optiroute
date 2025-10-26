import geopandas as gpd
from pymongo import MongoClient
import re
import os

# Connexion MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["opti_route_ai"]
roads_col = db["roads"]

# Vérifie que le fichier GeoJSON existe
geojson_path = os.path.join("data", "processed", "roads.geojson")
if not os.path.exists(geojson_path):
    print("❌ Fichier GeoJSON non trouvé :", geojson_path)
    exit(1)

# Charger le GeoJSON
roads_gdf = gpd.read_file(geojson_path)

docs = []
for _, r in roads_gdf.iterrows():
    osmid = r.get("osmid")

    # Nettoyage du champ osmid
    if isinstance(osmid, list):
        osmid_clean = osmid[0]
    elif isinstance(osmid, str):
        match = re.search(r"\d+", osmid)
        osmid_clean = int(match.group()) if match else None
    else:
        osmid_clean = osmid

    doc = {
        "osmid": int(osmid_clean) if osmid_clean else None,
        "name": r.get("name"),
        "highway": r.get("highway"),
        "length_m": float(r.geometry.length),
        "geometry": r.geometry.__geo_interface__,
    }
    docs.append(doc)

# Insertion dans MongoDB
if docs:
    roads_col.insert_many(docs)
    print(f"{len(docs)} routes importées dans MongoDB ✔️")
else:
    print("Aucune donnée à insérer.")
