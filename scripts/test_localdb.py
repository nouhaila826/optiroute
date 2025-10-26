from pymongo import MongoClient

# Connexion directe à MongoDB local
client = MongoClient("mongodb://localhost:27017/")

# Accès à ta base de données
db = client["opti_route_ai"]

print("✅ Connexion MongoDB réussie")
print("Collections disponibles :", db.list_collection_names())
