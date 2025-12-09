"""
Script pour télécharger les données Vélib depuis l'API officielle de Paris
et les importer dans MongoDB
"""

import requests
from pymongo import MongoClient, GEOSPHERE
from dotenv import load_dotenv
import os

# Charger les variables d'environnement
load_dotenv()

# Configuration MongoDB
username = os.getenv("MONGO_USERNAME", "admin")
password = os.getenv("MONGO_PASSWORD", "pass")
host = os.getenv("MONGO_HOST", "localhost")
port = int(os.getenv("MONGO_PORT", 27017))
database_name = os.getenv("MONGO_DATABASE", "base_test")
collection_name = os.getenv("MONGO_COLLECTION", "Vlib_paris")

print("=" * 60)
print("🚴 IMPORT DES DONNÉES VÉLIB DEPUIS L'API OFFICIELLE")
print("=" * 60)

# URL de l'API Vélib (Open Data Paris)
API_URL = "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/velib-disponibilite-en-temps-reel/records"

print("\n📥 Téléchargement des données depuis l'API Paris Open Data...")

try:
    # Paramètres pour récupérer toutes les stations (max 100 par page)
    all_stations = []
    offset = 0
    limit = 100
    
    while True:
        params = {
            "limit": limit,
            "offset": offset
        }
        
        response = requests.get(API_URL, params=params, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        records = data.get("results", [])
        
        if not records:
            break
            
        all_stations.extend(records)
        print(f"   📊 Récupéré {len(all_stations)} stations...")
        
        # Si on a moins de 'limit' résultats, c'est la dernière page
        if len(records) < limit:
            break
            
        offset += limit
    
    print(f"\n✅ {len(all_stations)} stations téléchargées")
    
    # Connexion à MongoDB
    print(f"\n🔌 Connexion à MongoDB ({host}:{port})...")
    client = MongoClient(f"mongodb://{username}:{password}@{host}:{port}/")
    db = client[database_name]
    collection = db[collection_name]
    
    # Supprimer les anciennes données
    print("🗑️  Suppression des anciennes données...")
    collection.delete_many({})
    
    # Formatter et insérer les nouvelles données
    print("💾 Insertion des nouvelles données...")
    
    formatted_stations = []
    for station in all_stations:
        # Extraire les informations importantes
        station_data = {
            "stationcode": station.get("stationcode"),
            "name": station.get("name"),
            "nom_arrondissement_communes": station.get("nom_arrondissement_communes"),
            "city": station.get("nom_arrondissement_communes", "Paris"),
            "numbikesavailable": station.get("numbikesavailable", 0),
            "ebike": station.get("ebike", 0),
            "mechanical": station.get("mechanical", 0),
            "numdocksavailable": station.get("numdocksavailable", 0),
            "capacity": station.get("capacity", 0),
            "is_installed": station.get("is_installed"),
            "is_returning": station.get("is_returning"),
            "is_renting": station.get("is_renting"),
            "duedate": station.get("duedate")
        }
        
        # Ajouter les coordonnées au format GeoJSON pour les requêtes géospatiales
        if "coordonnees_geo" in station and station["coordonnees_geo"]:
            geo = station["coordonnees_geo"]
            station_data["coord"] = {
                "type": "Point",
                "coordinates": [geo["lon"], geo["lat"]]  # [longitude, latitude]
            }
        
        formatted_stations.append(station_data)
    
    # Insertion en masse
    if formatted_stations:
        collection.insert_many(formatted_stations)
        print(f"✅ {len(formatted_stations)} stations insérées")
    
    # Créer l'index géospatial pour les recherches par proximité
    print("\n🗺️  Création de l'index géospatial...")
    try:
        collection.create_index([("coord", GEOSPHERE)])
        print("✅ Index géospatial créé")
    except Exception as e:
        print(f"⚠️  Index déjà existant ou erreur: {e}")
    
    # Afficher un exemple
    print("\n📋 Exemple de station :")
    sample = collection.find_one()
    if sample:
        print(f"   Nom: {sample.get('name')}")
        print(f"   Ville: {sample.get('city')}")
        print(f"   Vélos disponibles: {sample.get('numbikesavailable')}")
        print(f"   Vélos électriques: {sample.get('ebike')}")
        print(f"   Places libres: {sample.get('numdocksavailable')}")
        if 'coord' in sample:
            print(f"   Coordonnées: {sample['coord']['coordinates']}")
    
    print("\n" + "=" * 60)
    print("✅ IMPORT TERMINÉ AVEC SUCCÈS !")
    print("=" * 60)
    print(f"\n💡 Tu peux maintenant utiliser ton application Vélib Station Finder")
    
except requests.exceptions.RequestException as e:
    print(f"\n❌ Erreur lors du téléchargement : {e}")
    print("Vérifie ta connexion internet et réessaye")
except Exception as e:
    print(f"\n❌ Erreur : {e}")
    import traceback
    traceback.print_exc()
