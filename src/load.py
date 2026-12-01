import pandas as pd
import os
import logging
from sqlalchemy import create_engine

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def load_data(silver_dir, db_url):
    logging.info("=== DÉBUT DU CHARGEMENT (GOLD LAYER / DATA WAREHOUSE) ===")
    
    # Création du moteur de connexion à PostgreSQL
    engine = create_engine(db_url)
    
    # Liste des tables à charger
    tables = [
        "dim_customers",
        "dim_products",
        "dim_sellers",
        "dim_dates",
        "fact_orders",
        "fact_order_items"
    ]
    
    for table in tables:
        file_path = os.path.join(silver_dir, f"{table}.parquet")
        if os.path.exists(file_path):
            logging.info(f"Chargement de {table} dans PostgreSQL...")
            df = pd.read_parquet(file_path)
            
            # Envoi vers PostgreSQL (on remplace la table si elle existe déjà)
            df.to_sql(table, engine, if_exists='replace', index=False)
            logging.info(f" -> {table} chargée avec succès ({df.shape[0]} lignes)")
        else:
            logging.warning(f"⚠️ Fichier introuvable : {table}.parquet")
            
    logging.info("=== CHARGEMENT TERMINÉ AVEC SUCCÈS ===")

if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    SILVER_DIR = os.path.join(BASE_DIR, "data", "silver")
    
    # URL de connexion (le port est 5434, comme défini dans ton docker-compose)
    import os
    DB_URL = os.environ.get("DB_URL", "postgresql+psycopg2://olist_user11:olist11_password@localhost:5434/olist_dbz")
    
    load_data(SILVER_DIR, DB_URL)