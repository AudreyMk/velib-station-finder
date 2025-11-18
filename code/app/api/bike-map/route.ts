// =============================================
// ÉTAPE 1 : IMPORTS
// =============================================

// Importe les types et fonctions de Next.js pour créer une API Route
import { type NextRequest, NextResponse } from "next/server"

// =============================================
// ÉTAPE 2 : FONCTION POST - ENDPOINT DE L'API
// =============================================

// Cette fonction est appelée automatiquement quand une requête POST
// est envoyée vers /api/bike-map (depuis page.tsx)
// export async function = fonction exportée asynchrone
export async function POST(request: NextRequest) {
  
  try {
    // =============================================
    // ÉTAPE 3 : RÉCUPÉRATION DES DONNÉES ENVOYÉES
    // =============================================
    
    // Récupère le corps de la requête (les données JSON envoyées par page.tsx)
    const body = await request.json()
    
    // Extrait "address" et "radius" du corps
    // Si radius n'est pas fourni, utilise 2000 par défaut
    const { address, radius = 2000 } = body

    // =============================================
    // ÉTAPE 4 : VALIDATION DES DONNÉES
    // =============================================
    
    // Vérifie que l'adresse a bien été fournie
    if (!address) {
      // Si pas d'adresse : renvoie une erreur 400 (Bad Request)
      return NextResponse.json(
        { error: "Adresse requise" },  // Message d'erreur
        { status: 400 }                 // Code HTTP 400
      )
    }


    // ÉTAPE 5 : APPEL À L'API PYTHON FASTAPI
    // fetch() envoie une requête HTTP vers votre backend Python
    const response = await fetch('http://localhost:8000/stations', {
      method: 'POST',                    // Type de requête : POST
      headers: {
        'Content-Type': 'application/json',  // Format des données : JSON
      },
      body: JSON.stringify({             // Convertit les données en JSON
        adresse: address,                // Note : "address" devient "adresse" pour Python
        rayon: radius                    // Rayon de recherche
      })
    })

    // ÉTAPE 6 : VÉRIFICATION DE LA RÉPONSE PYTHON
    // Vérifie si la réponse de l'API Python est OK (code 200-299)
    if (!response.ok) {
      // Si erreur : récupère le message d'erreur de Python
      const errorData = await response.json()
      
      // Renvoie l'erreur au frontend avec le même code d'erreur
      return NextResponse.json(
        { error: errorData.error || "Erreur API" },  // Message d'erreur
        { status: response.status }                   // Code d'erreur de Python
      )
    }
    
    // ÉTAPE 7 : RENVOI DES DONNÉES AU FRONTEND
    // Extrait les données JSON de la réponse Python
    const data = await response.json()
    
    // Renvoie le HTML de la carte ET les stations complètes au frontend (page.tsx)
    return NextResponse.json({ 
      mapHtml: data.mapHtml,
      stations: data.stations
    })
    

    // Vous avez maintenant l'appel réel à votre API Python (au-dessus)
  
  } catch (error) {
    // =============================================
    // ÉTAPE 8 : GESTION DES ERREURS GLOBALES
    // =============================================
    
    // Si une erreur se produit n'importe où dans le try { ... }
    // (par exemple : API Python inaccessible, problème réseau, etc.)
    
    // Affiche l'erreur dans la console du serveur Next.js
    console.error("[v0] Error generating map:", error)
    
    // Renvoie une erreur 500 (Internal Server Error) au frontend
    return NextResponse.json(
      { error: "Erreur lors de la génération de la carte" },  // Message générique
      { status: 500 }                                          // Code HTTP 500
    )
  }
}

