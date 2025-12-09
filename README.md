# Vélib Station Finder

Application web pour trouver les stations Vélib les plus proches d'une adresse à Paris.

## Description

Cette application permet de :
- Rechercher des stations Vélib autour d'une adresse
- Visualiser les stations sur une carte interactive
- Voir le nombre de vélos disponibles, vélos électriques (⚡) et places libres
- Afficher la distance de chaque station
- **Realiser une Classification intelligente** des stations par niveau d'activité via machine learning (utilisation de la méthode KMeans)
- **Ajout d'une recommandations** contextuelles basées sur le clustering effectué

## Architecture

Le projet utilise 3 services principaux :

### 1. **MongoDB** (Base de données)
- Stocke les informations des stations Vélib de Paris ainsi que les informations issues du clustering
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

### 4. **🤖 Machine Learning** (K-Means Clustering)
- Analyse et classifie automatiquement les stations Vélib récupérer en ligne (classification sur un jeu de donnée)
- Identifie 4 types de stations selon leur utilisation
- Stocke les résultats dans MongoDB (collection `Vlib_clusters`)
- Fournit des recommandations contextuelles aux utilisateurs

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

#### Importer les données Vélib (cas d'usage temps réeel)
```powershell
python import_velib_data.py
```

Dans le cadre d'une utilisation temps réel, ce script télécharge les données en temps réel depuis l'API Paris Open Data et les importe dans MongoDB.

#### Lancer le clustering ML
```powershell
python clustering_stations.py
```

Ce script analyse les stations et crée 4 clusters pour classifier leur type d'activité. Les résultats sont sauvegardés dans MongoDB.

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
├── import_velib_data.py     # Import des données depuis l'API Paris Open Data
├── clustering_stations.py   # Clustering K-Means des stations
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
- `clustering_stations.py` : Script K-Means pour classifier les stations, générer les graphiques d'analyse et faire des recommendations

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
fastapi dev app.py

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

### Les marqueurs sont tous bleus (pas de clustering)
- Vérifie que la collection `Vlib_clusters` existe dans MongoDB
- Lance le clustering : `python clustering_stations.py`
- Redémarre FastAPI après le clustering

---

## Machine Learning - Clustering des stations

### Qu'est-ce que le clustering ?

Le clustering K-Means analyse automatiquement les **1503 stations Vélib** et les regroupe en **4 catégories** selon :
- Le nombre de vélos disponibles
- Le nombre de vélos électriques
- La capacité de la station
- Le taux d'occupation
- La localisation géographique

### Les 4 types de stations identifiés

| Cluster | Type | Caractéristiques | Utilité |
|---------|------|-----------------|---------|
| **Cluster 0** | 🟢 Stations moyennement actives | 72% d'occupation, 20 vélos en moyenne | Stations équilibrées, disponibilité stable |
| **Cluster 1** | 🔴 Stations sous-utilisées | 15% d'occupation, peu de vélos | Souvent vides, préférer une autre station |
| **Cluster 2** | 🟠 Grandes stations peu utilisées | 20% d'occupation, grande capacité | Stations surdimensionnées, faible demande |
| **Cluster 3** | 🟣 Stations très actives | 83% d'occupation, 39 vélos | Zones à forte demande, prendre un vélo rapidement |

### Lancer le clustering

```powershell
# Activer l'environnement virtuel
.venv\Scripts\Activate.ps1

# Lancer le script de clustering
python clustering_stations.py
```

**Ce script va :**
1. Récupérer les 1503 stations depuis MongoDB
2. Appliquer l'algorithme K-Means
3. Générer 3 graphiques d'analyse (`elbow_method.png`, etc.)
4. Créer une carte interactive (`clustering_map.html`)
5. Sauvegarder les résultats dans MongoDB (collection `Vlib_clusters`)

### Fichiers générés

Après l'exécution, tu obtiendras :
- `elbow_method.png` - Graphique pour déterminer le nombre optimal de clusters
- `clustering_capacity_vs_availability.png` - Scatter plot des clusters
- `clustering_occupation_distribution.png` - Distribution du taux d'occupation
- `clustering_map.html` - Carte interactive de toutes les stations colorées par cluster
- `clustering_results.csv` - Backup des résultats en CSV

### Intégration dans l'application

Les infos de clustering sont **automatiquement affichées** dans l'application web :

**Dans les popups de la carte :**
```
🏷️ Gare Montparnasse - René Mouchotte
📍 Paris • 162m
─────────────────
🚴 Vélos disponibles: 0
⚡ Vélos électriques: 0
🅿️ Places libres: 41
─────────────────
🔴 Station sous-utilisée
→ Souvent vide, préférez une autre station
```

**Couleurs des marqueurs :**
- 🟢 **Vert** = Stations moyennement actives (Cluster 0)
- 🔴 **Rouge** = Stations sous-utilisées (Cluster 1)
- 🟠 **Orange** = Grandes stations peu utilisées (Cluster 2)
- 🟣 **Violet** = Stations très actives (Cluster 3)

### Mise à jour des données

Pour rafraîchir les données et le clustering :

```powershell
# 1. Télécharger les nouvelles données Vélib
python import_velib_data.py

# 2. Relancer le clustering
python clustering_stations.py

# 3. Redémarrer l'application
fastapi dev app.py
```

> **Note** : Les données Vélib sont disponible en temps réel, mais pas utiliser en temps réel dans cette appli. Pour obtenir des données à jour il faut lancer `import_velib_data.py` régulièrement (par exemple via un cron job).


## Technologies utilisées

- **Backend** : Python, FastAPI, pymongo, geopy, folium
- **Frontend** : Next.js 14, React, TypeScript, shadcn/ui (utilisation d'IA V0byVercel)
- **Database** : MongoDB
- **DevOps** : Docker, Docker Compose

## Auteur

Projet réalisé dans le cadre du cours M2 Data par MAGNE Audrey.


