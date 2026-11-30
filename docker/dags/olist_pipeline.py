from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'email_on_failure': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'olist_etl_pipeline',
    default_args=default_args,
    description='Pipeline ETL complet pour le dataset Olist',
    schedule_interval='@daily', # S'exécute tous les jours
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['olist', 'etl'],
) as dag:

    # Tâche 1 : Extraction (Bronze)
    extract_task = BashOperator(
        task_id='extract_bronze',
        bash_command='cd /opt/airflow && python src/extract.py',
    )

    # Tâche 2 : Nettoyage (Silver)
    clean_task = BashOperator(
        task_id='clean_silver',
        bash_command='cd /opt/airflow && python src/clean.py',
    )

    # Tâche 3 : Chargement (Gold)
    load_task = BashOperator(
        task_id='load_gold',
        bash_command='cd /opt/airflow && python src/load.py',
    )

    # Définition de l'ordre d'exécution
    extract_task >> clean_task >> load_task