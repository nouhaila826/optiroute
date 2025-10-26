import os
import json
from geopy.distance import geodesic
from utils import db
import folium

# Chemin vers le fichier roads.geojson
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROADS_PATH = os.path.join(BASE_DIR, "data", "processed", "roads.geojson")

# Charger les routes
with open(ROADS_PATH, "r", encoding="utf-8") as f:
    roads = json.load(f)

# Fonction pour trouver le point de route le plus proche
def find_nearest_road(coord):
    min_dist = float("inf")
    nearest = None
    for feature in roads["features"]:
        for pt in feature["geometry"]["coordinates"]:
            road_coord = (pt[1], pt[0])  # inverser lon/lat pour geopy
            dist = geodesic(coord, road_coord).meters
            if dist < min_dist:
                min_dist = dist
                nearest = road_coord
    return nearest

# Récupérer les commandes en attente
orders = list(db.orders.find({"status": "en_attente"}))

# Créer la carte Folium centrée sur la zone
m = folium.Map(location=[33.25, -8.5], zoom_start=13)

# Simuler les livraisons
for order in orders:
    # Vérifier que le client existe
    client = db.clients.find_one({"client_id": order["client_id"]})
    if client is None:
        print(f"⚠ Client non trouvé pour la commande {order['order_id']}, skipping...")
        continue

    # Vérifier que le chauffeur existe
    driver = db.drivers.find_one({"_id": order["driver_id"]})
    if driver is None:
        print(f"⚠ Chauffeur non trouvé pour la commande {order['order_id']}, skipping...")
        continue

    driver_coord = (driver["latitude"], driver["longitude"])
    client_coord = (client["latitude"], client["longitude"])

    # Trouver les points de route les plus proches
    start = find_nearest_road(driver_coord)
    end = find_nearest_road(client_coord)

    # Calculer la distance en km
    distance = geodesic(start, end).km

    # Afficher dans la console
    print(f"Commande {order['order_id']} : {driver['name']} livre à {client['name']} ({distance:.2f} km)")

    # Mettre à jour le statut dans MongoDB
    db.orders.update_one(
        {"_id": order["_id"]},
        {"$set": {"status": "livrée"}}
    )

    # Ajouter les marqueurs et la ligne sur la carte
    folium.Marker(start, popup=f"Chauffeur: {driver['name']}", icon=folium.Icon(color='blue')).add_to(m)
    folium.Marker(end, popup=f"Client: {client['name']}", icon=folium.Icon(color='red')).add_to(m)
    folium.PolyLine([start, end], color="green", weight=2, opacity=0.8).add_to(m)

# Sauvegarder la carte
map_path = os.path.join(BASE_DIR, "delivery_map.html")
m.save(map_path)
print(f"Simulation terminée. Carte générée : {map_path}")
