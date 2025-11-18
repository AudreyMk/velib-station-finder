# Vélib Station Finder

Application web pour trouver les stations Vélib les plus proches d'une adresse à Paris.

## Description

Cette application permet de :
- Rechercher des stations Vélib autour d'une adresse
- Visualiser les stations sur une carte interactive
- Voir le nombre de vélos disponibles, vélos électriques (⚡) et places libres
- Afficher la distance de chaque station

## Architecture

Le projet utilise 3 services principaux :

### 1. **MongoDB** (Base de données)
- Stocke les informations des stations Vélib de Paris
- Tourne dans un conteneur Docker
- Port : `27017`

### 2. **FastAPI** (Backend Python)
- API REST qui récupère les stations proches d'une adresse
- Génère une carte Folium avec les marqueurs
- Port : `8000`

### 3. **Next.js** (Frontend)
- Interface utilisateur moderne avec React et TypeScript
- Fait le pont entre l'utilisateur et l'API Python
- Port : `3000`

## Installation

### Prérequis

- Python 3.10+ installé
- Node.js 18+ installé
- Docker Desktop installé et démarré
- pnpm installé (`npm install -g pnpm`)

### Étapes d'installation

#### Créer l'environnement virtuel Python
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

#### Installer les dépendances Python
```powershell
pip install -r requirements.txt
```

#### Installer les dépendances Next.js
```powershell
cd code
pnpm install
cd ..
```

#### Démarrer MongoDB (Docker)
```powershell
docker-compose up -d
```

> **Note** : Assure-toi que Docker Desktop est bien lancé avant cette commande.

## Lancer l'application

### Méthode rapide (tout en un)

Ouvre **3 terminaux** séparés et exécute :

**Terminal 1 - MongoDB** (si pas déjà lancé) :
```powershell
docker-compose up
```

**Terminal 2 - Backend FastAPI** :
```powershell
.venv\Scripts\Activate.ps1
fastapi dev app.py
```

**Terminal 3 - Frontend Next.js** :
```powershell
cd code
npm run dev
```

### Accéder à l'application
Une fois les 3 services démarrés :
- **Application web** : http://localhost:3002
- **API FastAPI** : http://localhost:8000/docs
- **MongoDB** : `mongodb://<username>:<password>@localhost:27017`

## Structure du projet

```
app_vlib/
├── app.py                   # API FastAPI principale
├── app_station_proche.py    # Logique de recherche des stations
├── folium_app.py            # Génération de la carte Folium
├── db_connection.py         # Connexion à MongoDB
├── requirements.txt         # Dépendances Python
├── docker-compose.yml       # Configuration MongoDB
├── .env                     # Variables d'environnement
│
└── code/                    # Application Next.js
    ├── app/
    │   ├── page.tsx         # Page principale
    │   └── api/
    │       └── bike-map/
    │           └── route.ts # API Route (proxy vers FastAPI)
    ├── components/          # Composants UI (shadcn/ui)
    └── package.json         # Dépendances Node.js
```

## Configuration

### Fichier `.env`
Contient les informations de connexion MongoDB :

```env
MONGO_HOST=localhost
MONGO_PORT=27017
MONGO_USERNAME=<votre_username>
MONGO_PASSWORD=<votre_password>
MONGO_DATABASE=base_test
MONGO_COLLECTION=Vlib_paris
```

## Comment ça marche ?

### Flux de données

```
Utilisateur entre une adresse
         ↓
Next.js (page.tsx) envoie la requête
         ↓
API Route (route.ts) fait le proxy
         ↓
FastAPI (app_2.py) reçoit la requête
         ↓
MongoDB retourne les stations proches
         ↓
Folium génère la carte HTML
         ↓
FastAPI renvoie { mapHtml, stations }
         ↓
Next.js affiche la carte et la liste
```

### Fichiers clés

**Python :**
- `app_2.py` : Point d'entrée de l'API avec l'endpoint `/stations`
- `app_station_proche.py` : Recherche les stations dans un rayon donné avec MongoDB `$near`
- `folium_app.py` : Crée la carte interactive avec les marqueurs

**Next.js :**
- `code/app/page.tsx` : Interface utilisateur avec formulaire et affichage
- `code/app/api/bike-map/route.ts` : Fait le pont entre Next.js et FastAPI

## Commandes utiles

### MongoDB

```powershell
# Démarrer MongoDB
docker-compose up -d

# Arrêter MongoDB
docker-compose down

# Voir les logs
docker-compose logs -f
```

### FastAPI

```powershell
# Lancer en mode développement
fastapi dev app_2.py

# Tester l'API
# Ouvre http://localhost:8000/docs
```

### Next.js

```powershell
cd code

# Lancer en mode développement
npm run dev

# Builder pour production
npm run build
```

## Dépannage

### MongoDB ne démarre pas
- Vérifie que Docker Desktop est bien lancé
- Port 27017 peut-être déjà utilisé : `docker ps`

### FastAPI erreur "Module not found"
- Active l'environnement virtuel : `.venv\Scripts\Activate.ps1`
- Réinstalle les dépendances : `pip install -r requirements.txt`

### Next.js erreur de compilation
```powershell
cd code
rm -r node_modules
pnpm install
```

### La carte ne s'affiche pas
- Vérifie que FastAPI tourne sur le port 8000
- Ouvre la console du navigateur (F12) pour voir les erreurs


## Technologies utilisées

- **Backend** : Python, FastAPI, pymongo, geopy, folium
- **Frontend** : Next.js 14, React, TypeScript, shadcn/ui
- **Database** : MongoDB
- **DevOps** : Docker, Docker Compose

## Auteur

Projet réalisé dans le cadre du cours M2 Data par MAGNE Audrey.


