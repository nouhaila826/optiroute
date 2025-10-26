# utils.py
import os
import time
import requests
from pymongo import MongoClient
from dotenv import load_dotenv

# Charger le fichier .env
load_dotenv()

# -------------------------
# Connexion MongoDB
# -------------------------
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "opti_route_ai")
client = MongoClient(MONGO_URI)
db = client[DB_NAME]  # <-- db est bien défini ici

# -------------------------
# Clés API
# -------------------------
WEATHER_KEY = os.getenv("WEATHER_KEY")
ORS_KEY = os.getenv("ORS_KEY")

# -------------------------
# Fonctions utilitaires
# -------------------------
def simulated_weather(lat, lon):
    """Retourne des données météo simulées"""
    return {"temp": 25, "description": "clear sky", "lat": lat, "lon": lon, "fetched_at": time.time()}

def simulated_traffic(route):
    """Retourne des données trafic simulées"""
    return {"route": route, "status": "light", "fetched_at": time.time()}

# -------------------------
# safe_get avec gestion 401/403
# -------------------------
_api_auth_errors_reported = set()

def safe_get(url, params=None, headers=None, timeout=10):
    """
    Effectue une requête GET sécurisée.
    - Retourne le JSON si succès.
    - Retourne None si erreur réseau ou HTTP 401/403.
    - Affiche un message clair une seule fois pour chaque type d'erreur 401/403.
    """
    try:
        r = requests.get(url, params=params, headers=headers, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.HTTPError:
        if r.status_code in (401, 403):
            if r.status_code not in _api_auth_errors_reported:
                print(f"API auth error {r.status_code} pour {url} : {r.text}")
                _api_auth_errors_reported.add(r.status_code)
            return None
        else:
            print(f"HTTPError {r.status_code} pour {url}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"Erreur réseau pour {url} : {e}")
        return None
