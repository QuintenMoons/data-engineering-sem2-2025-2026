from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import pandas as pd
import os
from sqlalchemy import create_engine

# === Configuratie (overgenomen uit je bestaande script) ===
DB_HOST = os.getenv("POSTGRES_HOST", "db")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "combined_weather")
DB_USER = os.getenv("POSTGRES_USER", "admin")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "password")
DB_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Pad naar de CSV bestanden (gebaseerd op je screenshot)
DATA_DIR = "/opt/airflow/dags/" 

def get_engine():
    return create_engine(DB_URL)

def process_csv_to_db(file_name, table_name):
    file_path = os.path.join(DATA_DIR, file_name)
    print(f"Inlezen van {file_path}...")
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Bestand {file_name} niet gevonden in {DATA_DIR}")

    # Inlezen (we gebruiken low_memory=False voor stabiliteit)
    df = pd.read_csv(file_path)
    
    # Optioneel: Tijdskolom naar datetime converteren als die bestaat
    if 'tijd' in df.columns:
        df['tijd'] = pd.to_datetime(df['tijd'])
    
    # Wegschrijven naar DB
    engine = get_engine()
    df.to_sql(table_name, engine, if_exists="replace", index=False)
    print(f"Succes! {len(df)} rijen geschreven naar tabel '{table_name}'.")

# === DAG Definitie ===
default_args = {
    "owner": "groep_extern",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="external_csv_to_db_pipeline",
    default_args=default_args,
    description="Inladen van externe CSV data naar de database",
    start_date=datetime(2024, 1, 1),
    schedule_interval="@daily",
    catchup=False,
    tags=["external", "csv"],
) as dag:

    # Task 1: Consumptie data
    load_consumptie = PythonOperator(
        task_id="load_consumptie_data",
        python_callable=process_csv_to_db,
        op_kwargs={"file_name": "consumptie_opgekuist_v3.csv", "table_name": "external_consumptie"}
    )

    # Task 2: Wind data
    load_wind = PythonOperator(
        task_id="load_wind_data",
        python_callable=process_csv_to_db,
        op_kwargs={"file_name": "wind-new.csv", "table_name": "external_wind"}
    )

    # Task 3: Productie data
    load_productie = PythonOperator(
        task_id="load_productie_data",
        python_callable=process_csv_to_db,
        op_kwargs={"file_name": "productie_comnbined.csv", "table_name": "external_productie"}
    )

    # De taken kunnen parallel draaien
    [load_consumptie, load_wind, load_productie]