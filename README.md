# 🛒 Olist E-Commerce Data Pipeline (ETL)

## 📖 Présentation du projet
Ce projet est un pipeline ETL (Extract, Transform, Load) complet de bout en bout. Il ingère des données brutes issues du dataset public **Olist** (e-commerce brésilien), les nettoie, les modélise en schéma en étoile (Star Schema), et les charge dans un Data Warehouse PostgreSQL. Les données sont ensuite visualisées via **Power BI**.

## 🏗️ Architecture du Pipeline

```mermaid
graph LR
    %% --- PHASE 1 : JUPYTERLAB ---
    subgraph JupyterLab [Environnement JupyterLab]
        A[Données brutes .csv] --> B[Data Profiling]
        B --> C[Nettoyage exploratoire]
        C --> D[Modèle en étoile .csv]
    end

    %% --- PHASES 3+ : VS CODE ---
    subgraph VSCode [Environnement VS Code + Terminal]
        D --> E[src/extract.py]
        E --> F[(Fichiers .parquet\n/data/bronze)]
        F --> G[src/clean.py]
        G --> H[(Fichiers .parquet\n/data/silver)]
        H --> I[src/load.py]
    end

    %% --- PHASE 6-8 : DOCKER ---
    subgraph Docker [Environnement Docker Desktop]
        I --> J[(PostgreSQL Container)]
        J --> K[Adminer Container]
        
        L[olist_pipeline Container] -.->|Exécute| E
        L -.->|Exécute| G
        L -.->|Exécute| I
    end

    %% --- PHASE 9 & 10 : POWER BI & GITHUB ---
    subgraph Outputs [Visualisation & Publication]
        J --> M[Dashboard Power BI]
        N[Git Push] --> O[README.md / GitHub]
    end

    %% --- STYLES ---
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style O fill:#bfb,stroke:#333,stroke-width:2px
    style F fill:#eee,stroke:#999,stroke-dasharray: 5 5
    style H fill:#eee,stroke:#999,stroke-dasharray: 5 5
    style J fill:#eee,stroke:#999,stroke-dasharray: 5 5
-------------------------------------------------------------------
🛠️ Technologies utilisées
Langage : Python 3.9 (Pandas, Numpy)

Stockage / Data Lake : Fichiers Parquet (Bronze / Silver / Gold)

Base de données : PostgreSQL 15 (via Docker)

Orchestration : Docker Compose

Visualisation : Power BI

Versioning : Git & GitHub

📂 Structure du projet
text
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
🚀 Comment lancer le projet ?
1. Prérequis
Docker Desktop installé et lancé.

Python 3.9+ (optionnel, si vous voulez exécuter les scripts localement).

Power BI Desktop (pour la visualisation).

2. Télécharger les données brutes
Les données n'étant pas versionnées sur GitHub (bonne pratique), vous devez télécharger le dataset Olist sur Kaggle.
Une fois téléchargés, placez les 9 fichiers .csv dans le dossier : data/bronze/.

3. Lancer l'infrastructure Docker
Ouvrez un terminal, placez-vous dans le dossier docker et lancez les conteneurs (PostgreSQL, Adminer, et le pipeline) :

bash
cd docker
docker-compose up -d
4. Exécuter le pipeline ETL
Toujours dans le dossier docker, lancez le script d'orchestration qui va exécuter l'extraction, le nettoyage et le chargement :

bash
docker-compose up olist_pipeline
(Attendez que le message --- PIPELINE TERMINE AVEC SUCCES --- apparaisse).

5. Se connecter au Data Warehouse (Power BI)
Ouvrez Power BI Desktop.

Cliquez sur Obtenir les données > Base de données PostgreSQL.

Remplissez les champs :

Serveur : localhost:5434

Base de données : olist_dbz

Nom d'utilisateur : olist_user11

Mot de passe : olist11_password

📊 Modèle de données (Star Schema)
Le Data Warehouse est modélisé avec :

2 Tables de Faits : fact_orders (commandes), fact_order_items (articles).

4 Tables de Dimensions : dim_customers, dim_products, dim_sellers, dim_dates.

📈 Résultats et KPIs
Analyse du Chiffre d'Affaires global et par État brésilien.

Suivi de l'évolution des ventes dans le temps.

Calcul du panier moyen et des délais de livraison.
