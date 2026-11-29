import pandas as pd
import os
import logging
import unicodedata

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def clean_data(bronze_dir, silver_dir):
    if not os.path.exists(silver_dir):
        os.makedirs(silver_dir)

    logging.info("=== DÉBUT DU NETTOYAGE (SILVER LAYER) ===")

    # --- 1. CHARGEMENT DES DONNÉES BRUTES ---
    logging.info("Chargement des données Parquet depuis Bronze...")
    orders = pd.read_parquet(os.path.join(bronze_dir, "olist_orders_dataset.parquet"))
    order_items = pd.read_parquet(os.path.join(bronze_dir, "olist_order_items_dataset.parquet"))
    payments = pd.read_parquet(os.path.join(bronze_dir, "olist_order_payments_dataset.parquet"))
    reviews = pd.read_parquet(os.path.join(bronze_dir, "olist_order_reviews_dataset.parquet"))
    products = pd.read_parquet(os.path.join(bronze_dir, "olist_products_dataset.parquet"))
    customers = pd.read_parquet(os.path.join(bronze_dir, "olist_customers_dataset.parquet"))
    sellers = pd.read_parquet(os.path.join(bronze_dir, "olist_sellers_dataset.parquet"))
    geo = pd.read_parquet(os.path.join(bronze_dir, "olist_geolocation_dataset.parquet"))
    translation = pd.read_parquet(os.path.join(bronze_dir, "product_category_name_translation.parquet"))

    # --- 2. NETTOYAGE DES TABLES BRUTES ---
    
    # A. Reviews
    logging.info("Nettoyage de Reviews...")
    reviews['review_comment_title'] = reviews['review_comment_title'].fillna('no_R_C_T')
    reviews['review_comment_message'] = reviews['review_comment_message'].fillna('no_R_C_M')

    # B. Products
    logging.info("Nettoyage de Products...")
    if isinstance(products["product_category_name"].dtype, pd.CategoricalDtype):
        if "unknown" not in products["product_category_name"].cat.categories:
            products["product_category_name"] = products["product_category_name"].cat.add_categories(["unknown"])
    products["product_category_name"] = products["product_category_name"].fillna("unknown")

    listing_cols = ["product_name_lenght", "product_description_lenght", "product_photos_qty"]
    for col in listing_cols:
        products[col] = products.groupby("product_category_name", observed=False)[col].transform(lambda s: s.fillna(s.median()))
        products[col] = products[col].fillna(products[col].median())

    dim_cols = ["product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"]
    for col in dim_cols:
        products[col] = products.groupby("product_category_name", observed=False)[col].transform(lambda s: s.fillna(s.median()))
        products[col] = products[col].fillna(products[col].median())

    # C. Geolocation
    logging.info("Nettoyage de Geolocation...")
    def clean_city(val):
        text = str(val).strip().lower()
        return "".join(ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch))
    
    geo["geolocation_city_clean"] = geo["geolocation_city"].map(clean_city)
    valid_geo = geo[geo["geolocation_lat"].between(-35, 7) & geo["geolocation_lng"].between(-75, -30)].copy()

    def top_value(series):
        modes = series.mode()
        return modes.iloc[0] if not modes.empty else series.iloc[0]

    geo_clean = valid_geo.groupby("geolocation_zip_code_prefix", as_index=False).agg(
        lat=("geolocation_lat", "median"),
        lng=("geolocation_lng", "median"),
        city=("geolocation_city_clean", top_value),
        state=("geolocation_state", top_value),
        n_points=("geolocation_lat", "count"),
    )

    # D. Customers & Sellers
    for df in [customers, sellers]:
        city_col = 'customer_city' if 'customer_city' in df.columns else 'seller_city'
        df[city_col] = df[city_col].str.lower().str.strip()

    # --- 3. CRÉATION DU MODÈLE EN ÉTOILE ---
    logging.info("Construction du Modèle en Étoile...")

    # FACT 1 : FACT_ORDERS
    fact_orders = orders.merge(customers, on="customer_id", how="left", validate="m:1")
    
    payments_agg = payments.groupby("order_id", as_index=False).agg(
        payment_value=("payment_value", "sum"),
        payment_installments=("payment_installments", "max"),
        payment_type=("payment_type", lambda x: ", ".join(sorted(x.dropna().astype(str).unique()))),
    )
    fact_orders = fact_orders.merge(payments_agg, on="order_id", how="left", validate="1:1")

    reviews_agg = reviews.groupby("order_id", as_index=False).agg(
        review_score=("review_score", "mean"),
        review_count=("review_score", "count"),
    )
    fact_orders = fact_orders.merge(reviews_agg, on="order_id", how="left", validate="1:1")

    date_cols = ['order_purchase_timestamp', 'order_approved_at', 'order_delivered_carrier_date', 'order_delivered_customer_date', 'order_estimated_delivery_date']
    for col in date_cols:
        fact_orders[col] = pd.to_datetime(fact_orders[col])

    # FACT 2 : FACT_ORDER_ITEMS
    fact_order_items = order_items.merge(
        fact_orders[['order_id', 'customer_id', 'order_purchase_timestamp']], 
        on='order_id', how='left', validate='m:1'
    )
    fact_order_items = fact_order_items.merge(
        products[['product_id', 'product_category_name']], 
        on='product_id', how='left', validate='m:1'
    )
    fact_order_items['shipping_limit_date'] = pd.to_datetime(fact_order_items['shipping_limit_date'])

    # DIM 1 : DIM_CUSTOMERS
    dim_customers = customers[['customer_id', 'customer_unique_id', 'customer_city', 'customer_state']].copy()
    dim_customers['customer_state'] = dim_customers['customer_state'].astype('category')

    # DIM 2 : DIM_PRODUCTS
    dim_products = products.merge(translation, on='product_category_name', how='left')
    dim_products = dim_products[['product_id', 'product_category_name', 'product_category_name_english', 'product_weight_g', 'product_length_cm', 'product_height_cm', 'product_width_cm']].copy()
    dim_products['product_category_name_english'] = dim_products['product_category_name_english'].fillna('unknown')

    # DIM 3 : DIM_SELLERS
    dim_sellers = sellers[['seller_id', 'seller_city', 'seller_state']].copy()
    dim_sellers['seller_state'] = dim_sellers['seller_state'].astype('category')

    # DIM 4 : DIM_DATES
    min_date = fact_orders['order_purchase_timestamp'].min()
    max_date = fact_orders['order_purchase_timestamp'].max()
    dim_dates = pd.DataFrame({'full_date': pd.date_range(start=min_date, end=max_date, freq='D')})
    dim_dates['date_id'] = dim_dates['full_date'].dt.strftime('%Y%m%d').astype(int)
    dim_dates['year'] = dim_dates['full_date'].dt.year
    dim_dates['month'] = dim_dates['full_date'].dt.month
    dim_dates['month_name'] = dim_dates['full_date'].dt.month_name()
    dim_dates['quarter'] = dim_dates['full_date'].dt.quarter
    dim_dates['day_of_week'] = dim_dates['full_date'].dt.dayofweek

    # --- 4. EXPORTATION DANS SILVER ---
    logging.info("Exportation des tables dans le dossier Silver...")
    
    tables_to_export = {
        "fact_orders": fact_orders,
        "fact_order_items": fact_order_items,
        "dim_customers": dim_customers,
        "dim_products": dim_products,
        "dim_sellers": dim_sellers,
        "dim_dates": dim_dates,
        "geolocation_clean": geo_clean
    }

    for name, df in tables_to_export.items():
        output_path = os.path.join(silver_dir, f"{name}.parquet")
        # On s'assure que les colonnes de type 'category' sont converties en string pour Parquet
        for col in df.select_dtypes(include=['category']).columns:
            df[col] = df[col].astype(str)
            
        df.to_parquet(output_path, index=False)
        logging.info(f" -> {name}.parquet exporté avec succès ({df.shape[0]} lignes)")

    logging.info("=== NETTOYAGE ET MODÉLISATION TERMINÉS AVEC SUCCÈS ===")

if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    BRONZE_DIR = os.path.join(BASE_DIR, "data", "bronze")
    SILVER_DIR = os.path.join(BASE_DIR, "data", "silver")
    
    clean_data(BRONZE_DIR, SILVER_DIR)