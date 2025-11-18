from pymongo import MongoClient, GEOSPHERE
import json
from dotenv import load_dotenv
import os

# --- Charger le fichier .env ---
load_dotenv()


def get_velib_collection():
    # --- Connexion à MongoDB ---
    # --- Récupération des variables d'environnement ---
    host = os.getenv("MONGO_HOST", "localhost")
    port = int(os.getenv("MONGO_PORT", 27017))
    username = os.getenv("MONGO_USERNAME")
    password = os.getenv("MONGO_PASSWORD")
    database_name = os.getenv("MONGO_DATABASE", "base_test")
    collection_name = os.getenv("MONGO_COLLECTION", "Vlib_paris")
    client = MongoClient(f"mongodb://{username}:{password}@{host}:{port}/")
    db = client[database_name]
    collection = db[collection_name]

    # --- Test de la connexion ---
    print("Bases de données disponibles :", client.list_database_names())

    # --- Transformation coordonnees_geo en GeoJSON si ce n'est pas déjà fait ---
    for doc in collection.find({"coord": {"$exists": False}}):
        if "coordonnees_geo" in doc:
            coord_dict = json.loads(doc["coordonnees_geo"])
            lon = coord_dict["lon"]
            lat = coord_dict["lat"]
            collection.update_one(
                {"_id": doc["_id"]},
                {"$set": {"coord": {"type": "Point", "coordinates": [lon, lat]}}}
            )

    # --- Création de l'index géospatial uniquement si pas déjà créé ---
    indexes = collection.index_information()
    if "coord_2dsphere" not in indexes:
        collection.create_index([("coord", GEOSPHERE)])
        print("Index géospatial créé.")
    else:
        print("Index géospatial déjà existant.")
    return collection