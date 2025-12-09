"""
Script de clustering K-Means pour regrouper les stations Vélib par comportement similaire
Analyse les stations selon : disponibilité, vélos électriques, capacité, localisation
"""

import pandas as pd
import numpy as np
from pymongo import MongoClient
from dotenv import load_dotenv
import os
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
import folium
from folium.plugins import MarkerCluster

# Configuration du style des graphiques
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)

print("=" * 80)
print("🤖 CLUSTERING DES STATIONS VÉLIB - Analyse par K-Means")
print("=" * 80)

# Chargement des variables d'environnement
load_dotenv()

# Configuration MongoDB
username = os.getenv("MONGO_USERNAME", "admin")
password = os.getenv("MONGO_PASSWORD", "pass")
host = os.getenv("MONGO_HOST", "localhost")
port = int(os.getenv("MONGO_PORT", 27017))
database_name = os.getenv("MONGO_DATABASE", "base_test")
collection_name = os.getenv("MONGO_COLLECTION", "Vlib_paris")

print(f"\n📊 Étape 1/5 : Connexion à MongoDB et récupération des données...")

# Connexion à MongoDB
client = MongoClient(f"mongodb://{username}:{password}@{host}:{port}/")
db = client[database_name]
collection = db[collection_name]

# Récupérer toutes les stations
stations = list(collection.find())
print(f"✅ {len(stations)} stations récupérées")

# Convertir en DataFrame pandas
df = pd.DataFrame(stations)

# Afficher un aperçu des données
print(f"\n📋 Aperçu des données :")
print(df[['name', 'city', 'numbikesavailable', 'ebike', 'capacity']].head())

print(f"\n🔧 Étape 2/5 : Préparation des données (feature engineering)...")

# Extraire les coordonnées (latitude et longitude)
df['latitude'] = df['coord'].apply(lambda x: x['coordinates'][1] if x else None)
df['longitude'] = df['coord'].apply(lambda x: x['coordinates'][0] if x else None)

# Supprimer les lignes avec des valeurs manquantes dans les colonnes critiques
df_clean = df.dropna(subset=['latitude', 'longitude', 'numbikesavailable', 'capacity', 'ebike'])

# Créer des features supplémentaires (en évitant les divisions par zéro)
df_clean['taux_occupation'] = (df_clean['numbikesavailable'] / df_clean['capacity'].replace(0, 1)) * 100
df_clean['taux_ebike'] = (df_clean['ebike'] / df_clean['numbikesavailable'].replace(0, 1)) * 100
df_clean['places_libres'] = df_clean['capacity'] - df_clean['numbikesavailable']

# Remplacer les valeurs infinies par NaN puis supprimer ces lignes
df_clean = df_clean.replace([np.inf, -np.inf], np.nan)
df_clean = df_clean.dropna(subset=['taux_occupation', 'taux_ebike'])

print(f"✅ {len(df_clean)} stations valides après nettoyage")
print(f"\n📊 Statistiques des features :")
print(df_clean[['numbikesavailable', 'ebike', 'capacity', 'taux_occupation']].describe())

print(f"\n🎯 Étape 3/5 : Application du clustering K-Means...")

# Sélectionner les features pour le clustering
features = ['numbikesavailable', 'ebike', 'capacity', 'taux_occupation', 'latitude', 'longitude']
X = df_clean[features].values

# Normalisation des données (important pour K-Means)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Méthode du coude pour déterminer le nombre optimal de clusters
print("\n🔍 Détermination du nombre optimal de clusters (méthode du coude)...")
inertia_values = []
K_range = range(2, 11)

for k in K_range:
    kmeans_temp = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans_temp.fit(X_scaled)
    inertia_values.append(kmeans_temp.inertia_)
    print(f"   K={k} : inertie = {kmeans_temp.inertia_:.2f}")

# Visualisation de la méthode du coude
# plt.figure(figsize=(10, 6))
# plt.plot(K_range, inertia_values, 'bo-')
# plt.xlabel('Nombre de clusters (K)', fontsize=12)
# plt.ylabel('Inertie (somme des distances au carré)', fontsize=12)
# plt.title('Méthode du coude - Détermination du nombre optimal de clusters', fontsize=14, fontweight='bold')
# plt.grid(True, alpha=0.3)
# plt.tight_layout()
# plt.savefig('elbow_method.png', dpi=300, bbox_inches='tight')
# print("\n✅ Graphique sauvegardé : elbow_method.png")

# Appliquer K-Means avec 4 clusters (à ajuster selon la méthode du coude)
n_clusters = 4
print(f"\n🎯 Application de K-Means avec {n_clusters} clusters...")
kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
df_clean['cluster'] = kmeans.fit_predict(X_scaled)

print(f"✅ Clustering terminé !")
print(f"\n📊 Répartition des stations par cluster :")
cluster_counts = df_clean['cluster'].value_counts().sort_index()
for cluster_id, count in cluster_counts.items():
    percentage = (count / len(df_clean)) * 100
    print(f"   Cluster {cluster_id} : {count} stations ({percentage:.1f}%)")

print(f"\n📈 Étape 4/5 : Analyse des caractéristiques de chaque cluster...")

# Statistiques par cluster
cluster_stats = df_clean.groupby('cluster')[['numbikesavailable', 'ebike', 'capacity', 'taux_occupation']].mean()
print(f"\n📊 Moyennes par cluster :")
print(cluster_stats.round(2))

# Nommer les clusters selon leurs caractéristiques
cluster_names = {}
for cluster_id in range(n_clusters):
    cluster_data = df_clean[df_clean['cluster'] == cluster_id]
    avg_bikes = cluster_data['numbikesavailable'].mean()
    avg_capacity = cluster_data['capacity'].mean()
    avg_occupation = cluster_data['taux_occupation'].mean()
    
    # Logique de nommage
    if avg_occupation > 70:
        name = "🟢 Stations très actives"
    elif avg_occupation > 40:
        name = "🟡 Stations moyennement actives"
    elif avg_capacity > 30:
        name = "🔵 Grandes stations peu utilisées"
    else:
        name = "🔴 Petites stations peu actives"
    
    cluster_names[cluster_id] = name
    print(f"\n{name} (Cluster {cluster_id}) :")
    print(f"   - Vélos disponibles : {avg_bikes:.1f}")
    print(f"   - Capacité moyenne : {avg_capacity:.1f}")
    print(f"   - Taux d'occupation : {avg_occupation:.1f}%")

# Ajouter les noms de clusters au DataFrame
df_clean['cluster_name'] = df_clean['cluster'].map(cluster_names)

print(f"\n🗺️  Étape 5/5 : Création des visualisations...")

# 1. Scatter plot : Capacité vs Disponibilité coloré par cluster
plt.figure(figsize=(12, 8))
scatter = plt.scatter(df_clean['capacity'], df_clean['numbikesavailable'], 
                     c=df_clean['cluster'], cmap='viridis', alpha=0.6, s=100)
plt.xlabel('Capacité de la station', fontsize=12)
plt.ylabel('Nombre de vélos disponibles', fontsize=12)
plt.title('Clustering des stations Vélib : Capacité vs Disponibilité', fontsize=14, fontweight='bold')
plt.colorbar(scatter, label='Cluster')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('clustering_capacity_vs_availability.png', dpi=300, bbox_inches='tight')
print("✅ Graphique sauvegardé : clustering_capacity_vs_availability.png")

# 2. Box plot : Distribution de l'occupation par cluster
plt.figure(figsize=(12, 8))
df_clean.boxplot(column='taux_occupation', by='cluster', figsize=(12, 8))
plt.suptitle('')
plt.title('Distribution du taux d\'occupation par cluster', fontsize=14, fontweight='bold')
plt.xlabel('Cluster', fontsize=12)
plt.ylabel('Taux d\'occupation (%)', fontsize=12)
plt.tight_layout()
plt.savefig('clustering_occupation_distribution.png', dpi=300, bbox_inches='tight')
print("✅ Graphique sauvegardé : clustering_occupation_distribution.png")

# 3. Carte interactive avec les clusters
print("\n🗺️  Création de la carte interactive...")

# Centre de la carte (Paris)
center_lat = df_clean['latitude'].mean()
center_lon = df_clean['longitude'].mean()

# Créer la carte
m = folium.Map(location=[center_lat, center_lon], zoom_start=12, tiles='OpenStreetMap')

# Couleurs par cluster
colors = ['green', 'red', 'orange', 'purple', 'lightgreen', 'pink', 'gray', 'black']

# Ajouter les stations par cluster
for cluster_id in range(n_clusters):
    cluster_data = df_clean[df_clean['cluster'] == cluster_id]
    cluster_color = colors[cluster_id % len(colors)]
    
    for _, station in cluster_data.iterrows():
        popup_text = f"""
        <b>{station['name']}</b><br>
        {cluster_names[cluster_id]}<br>
        ---<br>
        Vélos disponibles : {station['numbikesavailable']}<br>
        Vélos électriques : {station['ebike']}<br>
        Capacité : {station['capacity']}<br>
        Occupation : {station['taux_occupation']:.1f}%
        """
        
        folium.CircleMarker(
            location=[station['latitude'], station['longitude']],
            radius=5,
            popup=folium.Popup(popup_text, max_width=300),
            color=cluster_color,
            fill=True,
            fillColor=cluster_color,
            fillOpacity=0.7
        ).add_to(m)

# Ajouter une légende
legend_html = '''
<div style="position: fixed; 
     bottom: 50px; left: 50px; width: 300px; height: auto; 
     background-color: white; z-index:9999; font-size:14px;
     border:2px solid grey; border-radius: 5px; padding: 10px">
     <p style="margin-bottom: 5px; font-weight: bold;">Légende des clusters :</p>
'''

for cluster_id in range(n_clusters):
    cluster_color = colors[cluster_id % len(colors)]
    legend_html += f'<p style="margin: 5px 0;"><span style="color: {cluster_color};">●</span> {cluster_names[cluster_id]}</p>'

legend_html += '</div>'
m.get_root().html.add_child(folium.Element(legend_html))

# Sauvegarder la carte
m.save('clustering_map.html')
print("✅ Carte interactive sauvegardée : clustering_map.html")

print("\n🔄 Sauvegarde des clusters dans MongoDB...")

# Stocker les résultats dans MongoDB (collection séparée)
collection_clusters = db["Vlib_clusters"]
collection_clusters.delete_many({})  # Supprimer les anciennes données

# Préparer les données à insérer
clusters_data = []
for _, row in df_clean.iterrows():
    clusters_data.append({
        "name": row['name'],
        "cluster_id": int(row['cluster']),
        "cluster_name": row['cluster_name'],
        "taux_occupation": float(row['taux_occupation']),
        "avg_bikes": float(row['numbikesavailable']),
        "capacity": int(row['capacity'])
    })

# Insertion en masse
if clusters_data:
    collection_clusters.insert_many(clusters_data)
    print(f"✅ {len(clusters_data)} clusters insérés dans MongoDB (collection Vlib_clusters)")

# Créer un index sur le nom pour jointure rapide
collection_clusters.create_index("name")

print("\n" + "=" * 80)
print("✅ CLUSTERING TERMINÉ AVEC SUCCÈS !")
print("=" * 80)
print(f"\n📁 Fichiers générés :")
print("   1. elbow_method.png - Graphique pour choisir le nombre de clusters")
print("   2. clustering_capacity_vs_availability.png - Scatter plot des clusters")
print("   3. clustering_occupation_distribution.png - Distribution par cluster")
print("   4. clustering_map.html - Carte interactive (ouvre dans un navigateur)")
print(f"\n💾 Base de données :")
print(f"   - Collection 'Vlib_clusters' créée avec {len(clusters_data)} entrées")
print(f"\n💡 Interprétation :")
print("   - Chaque couleur sur la carte représente un type de station différent")
print("   - Les clusters révèlent les patterns d'utilisation des Vélib à Paris")
print("   - Tu peux utiliser ces insights pour optimiser le rééquilibrage des vélos")

# Sauvegarder aussi en CSV (optionnel, pour backup)
df_clean[['name', 'city', 'numbikesavailable', 'ebike', 'capacity', 'taux_occupation', 
          'cluster', 'cluster_name', 'latitude', 'longitude']].to_csv('clustering_results.csv', index=False)
print("\n💾 Backup CSV : clustering_results.csv")
