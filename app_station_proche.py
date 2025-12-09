from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import json
from db_connection import get_velib_collection


def get_nearest_velib(adresse, rayon=2000):
    collection = get_velib_collection()
    # --- Input de l'adresse ---
    #adresse = input("Entrez une adresse à Paris : ")
    #rayon = int(input("Entrez le rayon de recherche en mètres : "))
        
    # Accéder aussi à la collection des clusters
    collection_clusters = collection.database["Vlib_clusters"]
    

    # --- Géocodage ---
    geolocator = Nominatim(user_agent="velib_locator")
    location = geolocator.geocode(adresse, timeout=10)

    if not location:
        print("Adresse introuvable 😕")
        return []

    user_coords = [location.longitude, location.latitude]
    print(f"Adresse convertie en coordonnées : {user_coords}")

    nearest_station = collection.find(
        {
            "coord": {
                "$near": {
                    "$geometry": {"type": "Point", "coordinates": user_coords},
                    "$maxDistance": rayon  # distance max en mètres
                }
            }
        }
    ).limit(10)

    stations_list = []
    for station in nearest_station:
        name = station.get("name", "Nom non disponible")
        coord = station.get("coord", {}).get("coordinates", [0, 0])
        num_bikes = station.get("numbikesavailable", 0)
        ebike = station.get("ebike", 0)
        bike_stands = station.get("numdocksavailable", 0)
        city = station.get("city", "Paris")
        
        # Calculer la distance
        station_coords = (coord[1], coord[0])  # latitude, longitude
        user_coords_geo = (location.latitude, location.longitude)
        distance = geodesic(user_coords_geo, station_coords).meters
        
        # Récupérer les infos de clustering
        cluster_info = collection_clusters.find_one({"name": name})
        
        # Définir les descriptions par cluster
        cluster_descriptions = {
            0: "→ Station équilibrée, disponibilité moyenne",
            1: "→ Souvent vide, recommandé de choisir une autre station",
            2: "→ Grande station avec peu de vélos actuellement",
            3: "→ Souvent pleine de vélos, bon choix !"
        }
        
        if cluster_info:
            cluster_id = cluster_info.get('cluster_id', -1)
            cluster_name = cluster_info.get('cluster_name', 'Inconnu')
            cluster_description = cluster_descriptions.get(cluster_id, "→ Données non disponibles")
        else:
            cluster_id = -1
            cluster_name = "Non analysé"
            cluster_description = "→ Données de clustering non disponibles"
        
        stations_list.append({
            "name": name, 
            "coord": coord,
            "available_bikes": num_bikes,
            "ebike": ebike,
            "available_bike_stands": bike_stands,
            "city": city,
            "distance": round(distance, 2),
            "cluster_id": cluster_id,
            "cluster_name": cluster_name,
            "cluster_description": cluster_description
        })
    return user_coords, stations_list


user_coords, stations = get_nearest_velib("Tour Eiffel, Paris", 500)
print("User Coordinates:", user_coords)
print("Stations:", stations)

