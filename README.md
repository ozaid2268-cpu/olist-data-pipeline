# 🛒 Olist E-Commerce Data Pipeline (ETL)

## 📖 Présentation du projet
Ce projet est un pipeline ETL (Extract, Transform, Load) complet de bout en bout. Il ingère des données brutes issues du dataset public **Olist** (e-commerce brésilien), les nettoie, les modélise en schéma en étoile (Star Schema), et les charge dans un Data Warehouse PostgreSQL. Les données sont ensuite visualisées via **Power BI**.

## 🏗️ Architecture du Pipeline
Voici le schéma global de mon architecture :

![Architecture du Pipeline](https://github.com/ozaid2268-cpu/olist-data-pipeline/blob/main/Olist_Architecture.png?raw=true)

-------------------------------------------------------------------
## 🛠️ Technologies utilisées
- **Langage** : Python (Pandas, NumPy, PyArrow)
- **Bronze / Silver** : fichiers Parquet
- **Gold** : Data Warehouse PostgreSQL 15 (schéma en étoile)
- **Infrastructure et orchestration** : Docker Compose (exécution séquentielle `extract → clean → load`)
- **Visualisation** : Power BI Desktop
- **Versioning** : Git & GitHub

## 📂 Structure du projet

```text
├── data/                  # (Ignoré par Git) Contient les données brutes et transformées
│   ├── bronze/            # Fichiers CSV et Parquet bruts
│   └── silver/            # Fichiers Parquet nettoyés (Modèle en étoile)
├── src/                   # Code source Python
│   ├── extract.py         # Script d'extraction (CSV -> Parquet)
│   ├── clean.py           # Script de nettoyage et modélisation
│   └── load.py            # Script de chargement vers PostgreSQL
├── docker/                # Configuration de l'infrastructure
│   └── docker-compose.yml # Définit PostgreSQL, Adminer et le pipeline
├── .gitignore
└── README.md
```

## 🚀 Comment lancer le projet ?

### 1. Prérequis
- **Docker Desktop** installé et lancé.
- **Python 3.9+** (optionnel, si vous voulez exécuter les scripts localement).
- **Power BI Desktop** (pour la visualisation).

### 2. Télécharger les données brutes
Les données n'étant pas versionnées sur GitHub (bonne pratique), vous devez télécharger le dataset Olist sur **Kaggle**.
Une fois téléchargés, placez les 9 fichiers `.csv` dans le dossier : `data/bronze/`.

### 3. Lancer l'infrastructure Docker
Ouvrez un terminal, placez-vous dans le dossier `docker` et lancez les conteneurs (PostgreSQL, Adminer, et le pipeline) :

```bash
cd docker
docker-compose up -d
```

### 4. Exécuter le pipeline ETL
Toujours dans le dossier `docker`, lancez le script d'orchestration qui va exécuter l'extraction, le nettoyage et le chargement :

```bash
docker-compose up olist_pipeline
```

*(Attendez que le message `--- PIPELINE TERMINE AVEC SUCCES ---` apparaisse).*

### 5. Se connecter au Data Warehouse (Power BI)
1. Ouvrez **Power BI Desktop**.
2. Cliquez sur **Obtenir les données > Base de données PostgreSQL**.
3. Remplissez les champs :
   - **Serveur** : `localhost:5434`
   - **Base de données** : `olist_dbz`
   - **Nom d'utilisateur** : `olist_user11`
   - **Mot de passe** : `olist11_password`

## 📊 Modèle de données (Star Schema)

Le Data Warehouse PostgreSQL est modélisé en schéma en étoile :

- **2 tables de faits** : `fact_orders` (commandes), `fact_order_items` (articles)
- **4 tables de dimensions** : `dim_customers`, `dim_products`, `dim_sellers`, `dim_dates`

![Modèle de données Power BI](https://github.com/ozaid2268-cpu/olist-data-pipeline/blob/main/Modele_schema.png?raw=true)

*Vue du modèle dans Power BI Desktop : relations de type un-à-plusieurs (1:*) entre les dimensions et les tables de faits.*

## 📈 Résultats et KPIs

Le dashboard Power BI, connecté au Data Warehouse PostgreSQL, présente les indicateurs suivants :

| KPI | Valeur |
|---|---|
| 📦 Total des commandes | **99 441** |
| 💰 Chiffre d'affaires (somme des prix des articles) | **13,59 M R$** |
| 🛒 Panier moyen | **136,68 R$** |
| 🚚 Délai de livraison moyen | **12,5 jours** |
| ⭐ Note moyenne des avis clients | **4,09 / 5** |

### Analyses disponibles
- **Statut des commandes** : 97,02 % des commandes sont livrées (96,48 K sur 99,44 K).
- **Répartition géographique** : carte du Brésil du chiffre d'affaires par État.
- **Catégories de produits** : classement des catégories par chiffre d'affaires.
- **Évolution temporelle** : suivi du chiffre d'affaires par mois et par année.

![Dashboard Power BI](https://github.com/ozaid2268-cpu/olist-data-pipeline/blob/main/dashboard_Olist_buss.png?raw=true)
