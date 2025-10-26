# scripts/02_generate_entities.py
import random
from utils import db, fake

# drop old
for c in ["clients","drivers","orders"]:
    db[c].drop()

# clients
clients = []
for i in range(50):
    clients.append({
        "client_id": f"C{i:03}",
        "name": fake.name(),
        "address": fake.address(),
        "latitude": 33.256 + random.uniform(-0.03, 0.03),
        "longitude": -8.509 + random.uniform(-0.03, 0.03)
    })
db["clients"].insert_many(clients)
print("Inserted", len(clients), "clients")

# drivers
drivers = []
for i in range(10):
    drivers.append({
        "driver_id": f"D{i:02}",
        "name": fake.first_name(),
        "vehicle_capacity_kg": random.choice([50,100,150]),
        "speed_kmh": random.choice([30,40,50]),
        "latitude": 33.256 + random.uniform(-0.02, 0.02),
        "longitude": -8.509 + random.uniform(-0.02, 0.02),
        "status": "available"
    })
db["drivers"].insert_many(drivers)
print("Inserted", len(drivers), "drivers")

# orders
orders = []
for i in range(100):
    client = random.choice(clients)
    orders.append({
        "order_id": f"O{i:04}",
        "client_id": client["client_id"],
        "weight_kg": round(random.uniform(2,50),2),
        "priority": random.choice(["haute","normale","basse"]),
        "status": "pending"
    })
db["orders"].insert_many(orders)
print("Inserted", len(orders), "orders")
