import pandas as pd
import os
import logging

# Configuration des logs pour voir ce qui se passe dans le terminal
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def extract_data(input_dir, output_dir):
    """
    Lit les fichiers CSV de la couche Bronze et les sauvegarde en Parquet.
    """
    # Création du dossier de sortie s'il n'existe pas
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    # Liste des 9 fichiers à extraire
    files = [
        'olist_customers_dataset.csv',
        'olist_geolocation_dataset.csv',
        'olist_order_items_dataset.csv',
        'olist_order_payments_dataset.csv',
        'olist_order_reviews_dataset.csv',
        'olist_orders_dataset.csv',
        'olist_products_dataset.csv',
        'olist_sellers_dataset.csv',
        'product_category_name_translation.csv'
    ]
    
    for file in files:
        file_path = os.path.join(input_dir, file)
        
        if os.path.exists(file_path):
            logging.info(f"Lecture du fichier : {file}")
            
            # Lecture du CSV
            df = pd.read_csv(file_path)
            
            # Nom du fichier de sortie (on remplace .csv par .parquet)
            output_file = file.replace('.csv', '.parquet')
            output_path = os.path.join(output_dir, output_file)
            
            # Sauvegarde en Parquet
            df.to_parquet(output_path, index=False)
            logging.info(f" -> Sauvegardé avec succès : {output_file} ({df.shape[0]} lignes)")
        else:
            logging.warning(f"⚠️ Fichier introuvable : {file}")

if __name__ == "__main__":
    # Définition des chemins absolus basés sur l'emplacement du script
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    INPUT_DIR = os.path.join(BASE_DIR, "data", "bronze")
    OUTPUT_DIR = os.path.join(BASE_DIR, "data", "bronze") # On sauvegarde à côté des CSV
    
    logging.info("=== DÉBUT DE L'EXTRACTION (PHASE 3) ===")
    extract_data(INPUT_DIR, OUTPUT_DIR)
    logging.info("=== EXTRACTION TERMINÉE ===")