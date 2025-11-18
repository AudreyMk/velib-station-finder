from fastapi.responses import JSONResponse
import folium
from app_station_proche import get_nearest_velib 

# offre des fonctions pour générer une carte Folium et une liste de distances

## fonction 1: pour générer la carte et les marquerurs de positions
def generate_map(adresse, rayon=2000):
    user_coords, stations_list = get_nearest_velib(adresse, rayon=rayon)
    #print("User Coordinates:", user_coords)

    user_coords = [user_coords[1], user_coords[0]]

    # Utilisation d'un tile sans attribution requise
    m = folium.Map(
        location=user_coords, # location permet de centrer la carte sur des coordonnées spécifiques
        zoom_start= 15,         # zoom_start définit le niveau de zoom initial
        tiles="OpenStreetMap" # Utilisation d'un style de carte sans attribution obligatoire
        )

    folium.Marker(
        location=user_coords,# location des coordonnées du marqueur
        tooltip="Click me!", # tooltip affiche un texte au survol
        popup= adresse, # popup affiche un texte au clic (tu peux personaliser avec le nom du lieux correspondant)
        icon=folium.Icon(icon="cloud"), # icon personnalise l'icône du marqueur et icon définit le type d'icône
    ).add_to(m)

    for station in stations_list:
        folium.Marker(
            location=[station["coord"][1], station["coord"][0]], # Inverser lon/lat pour folium
            tooltip=station["name"],
            popup=f"Station: {station['name']}",
            icon=folium.Icon(icon="cloud", color="green"),
        ).add_to(m)

    # Ne plus ouvrir automatiquement dans le navigateur
    # m.show_in_browser() 
    # Ne plus sauvegarder le fichier
    # m.save("index.html")
    return m

## fonction 2: pour générer la liste des distances et nombre de vélos disponibles
def generate_distance_list(adresse, rayon=2000):
    """
    Récupère les stations proches et extrait les listes de distances et nombre de vélos disponibles
    """
    user_coords, stations_list = get_nearest_velib(adresse, rayon=rayon)
    
    # Extraire les distances et nombre de vélos de chaque station
    distance_meters_list = [station["distance"] for station in stations_list]
    number_bikes_list = [station["available_bikes"] for station in stations_list]
    
    return distance_meters_list, number_bikes_list


