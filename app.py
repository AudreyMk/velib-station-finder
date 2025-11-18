from fastapi import FastAPI
from fastapi.responses import JSONResponse
from app_station_proche import get_nearest_velib
from pydantic import BaseModel
from folium_app import generate_distance_list, generate_map
from fastapi.middleware.cors import CORSMiddleware 

app = FastAPI(title="API Stations Vélib Paris")
# Configuration CORS pour Next.js
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AdresseRequest(BaseModel):
    adresse: str
    rayon: int = 2000

@app.post("/stations")
def stations(req: AdresseRequest):
    """
    Retourne les stations Vélib les plus proches d'une adresse donnée avec la carte et les détails.
    """
    # Générer la carte
    m = generate_map(req.adresse, req.rayon)
    
    # Récupérer les stations complètes
    user_coords, stations_list = get_nearest_velib(req.adresse, req.rayon)
    
    if not m or not stations_list:
        return JSONResponse(
            content={"error": "Adresse introuvable ou aucune station à proximité"},
            status_code=404
        )
    
    # Convertir la carte Folium en HTML
    map_html = m._repr_html_()
    
    # Les stations sont déjà au bon format depuis get_nearest_velib
    return JSONResponse(content={
        "mapHtml": map_html,
        "stations": stations_list
    })

