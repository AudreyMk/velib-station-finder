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
        # Définir la couleur selon le cluster
        cluster_id = station.get("cluster_id", -1)
        
        # Mapping des couleurs par cluster
        cluster_colors = {
            0: "green",      # Stations moyennement actives
            1: "red",        # Stations sous-utilisées
            2: "orange",     # Grandes stations sous-utilisées
            3: "purple"      # Stations très actives
        }
        marker_color = cluster_colors.get(cluster_id, "blue")  # bleu par défaut si pas de cluster
        
        # Créer le popup avec toutes les infos
        popup_html = f"""
        <div style="font-family: Arial, sans-serif; width: 250px;">
            <h4 style="margin: 0 0 10px 0; color: #2c3e50;">{station['name']}</h4>
            <p style="margin: 5px 0; color: #7f8c8d; font-size: 12px;">📍 {station['city']} • {station['distance']}m</p>
            <hr style="margin: 10px 0; border: none; border-top: 1px solid #ecf0f1;">
            
            <div style="margin: 8px 0;">
                <span style="font-weight: bold;">🚴 Vélos disponibles:</span> {station['available_bikes']}
            </div>
            <div style="margin: 8px 0;">
                <span style="font-weight: bold;">⚡ Vélos électriques:</span> {station['ebike']}
            </div>
            <div style="margin: 8px 0;">
                <span style="font-weight: bold;">🅿️ Places libres:</span> {station['available_bike_stands']}
            </div>
            
            <hr style="margin: 10px 0; border: none; border-top: 1px solid #ecf0f1;">
            
            <div style="background-color: #ecf0f1; padding: 10px; border-radius: 5px; margin-top: 10px;">
                <div style="font-weight: bold; color: #2c3e50; margin-bottom: 5px;">
                    {station.get('cluster_name', 'Non analysé')}
                </div>
                <div style="font-size: 12px; color: #34495e;">
                    {station.get('cluster_description', '')}
                </div>
            </div>
        </div>
        """
        
        folium.Marker(
            location=[station["coord"][1], station["coord"][0]], # Inverser lon/lat pour folium
            tooltip=station["name"],
            popup=folium.Popup(popup_html, max_width=300),
            icon=folium.Icon(icon="bicycle", color=marker_color, prefix='fa'),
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


