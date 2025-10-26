from utils import db  # Connexion MongoDB dans utils.py
from geopy.distance import geodesic

# Récupération des données depuis MongoDB
clients = list(db.clients.find())
drivers = list(db.drivers.find())
orders = list(db.orders.find())

# Assignation simple des commandes aux chauffeurs (round-robin)
for i, order in enumerate(orders):
    driver = drivers[i % len(drivers)]
    db.orders.update_one(
        {"_id": order["_id"]},
        {"$set": {"driver_id": driver["_id"], "status": "en_attente"}}
    )

print(f"{len(orders)} commandes assignées à {len(drivers)} chauffeurs.")
