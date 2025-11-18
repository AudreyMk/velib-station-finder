from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import json
from db_connection import get_velib_collection


def get_nearest_velib(adresse, rayon=2000):
    collection = get_velib_collection()
    # --- Input de l'adresse ---
    #adresse = input("Entrez une adresse à Paris : ")
    #rayon = int(input("Entrez le rayon de recherche en mètres : "))

    # --- Géocodage ---
    geolocator = Nominatim(user_agent="velib_locator")
    location = geolocator.geocode(adresse, timeout=10)

    if not location:
        print("Adresse introuvable 😕")
        #exit()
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
        
        stations_list.append({
            "name": name, 
            "coord": coord,
            "available_bikes": num_bikes,
            "ebike": ebike,
            "available_bike_stands": bike_stands,
            "city": city,
            "distance": round(distance, 2)
        })
    return user_coords, stations_list


user_coords, stations = get_nearest_velib("Tour Eiffel, Paris", 500)
print("User Coordinates:", user_coords)
print("Stations:", stations)

