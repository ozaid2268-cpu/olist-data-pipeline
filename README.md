# 🛒 Olist E-Commerce Data Pipeline (ETL)

## 📖 Présentation du projet
Ce projet est un pipeline ETL (Extract, Transform, Load) complet de bout en bout. Il ingère des données brutes issues du dataset public **Olist** (e-commerce brésilien), les nettoie, les modélise en schéma en étoile (Star Schema), et les charge dans un Data Warehouse PostgreSQL. Les données sont ensuite visualisées via **Power BI**.

-----------------------------------------------------------------
## 🏗️ Architecture du Pipeline

```text
[CSV Bruts] 
    ↓ (Extraction)
[Bucket Bronze] -> Fichiers Parquet
    ↓ (Nettoyage & Modélisation Pandas)
[Bucket Silver] -> Tables de Faits & Dimensions
    ↓ (Chargement SQLAlchemy)
[Data Warehouse PostgreSQL (Docker)] 
    ↓ (Visualisation)
[Dashboard Power BI]

---------------------------------------------------------

## 🛠️ Technologies utilisées

Langage : Python 3.9 (Pandas, Numpy)

Stockage / Data Lake : Fichiers Parquet (Bronze / Silver / Gold)

Base de données : PostgreSQL 15 (via Docker)

Orchestration : Docker Compose

Visualisation : Power BI

Versioning : Git & GitHub

------------------------------------------------------------------
Structure du projet:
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