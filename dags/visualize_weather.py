import pandas as pd
import matplotlib.pyplot as plt
import os
from sqlalchemy import create_engine

def create_weather_plot(output_path):
    # Check of we in Docker draaien of lokaal
    host = os.getenv("POSTGRES_HOST", "localhost") 
    
    # Gebruik de variabelen voor de connectie
    conn_str = f"postgresql://admin:password@{host}:5432/combined_weather"
    engine = create_engine(conn_str)

    # 1. Data ophalen
    query = "SELECT datum, open_meteo_radiation, kmi_radiation_avg, kaggle_radiation_avg FROM combined_weather ORDER BY datum ASC"
    df = pd.read_sql(query, engine)
    engine.dispose()

    if df.empty:
        print("Tabel is nog leeg, kan geen grafiek maken.")
        return

    # 2. Voorbereiden
    df['datum'] = pd.to_datetime(df['datum'])
    df = df.set_index('datum')

    # --- NIEUW: Vervang alle NULL/NaN waarden door 0 ---
    # Dit zorgt ervoor dat de lijnen in de grafiek niet onderbroken worden
    df = df.fillna(0)
    # --------------------------------------------------

    # 3. Plotten
    plt.figure(figsize=(12, 6))
    
    plt.plot(df.index, df['open_meteo_radiation'], color='purple', label='Open Meteo', linewidth=1.5)
    plt.plot(df.index, df['kmi_radiation_avg'], color='red', label='KMI Gemiddelde', linewidth=1.5)
    plt.plot(df.index, df['kaggle_radiation_avg'], color='orange', label='Kaggle Data', linewidth=2)

    # Styling
    plt.title('Stralingsvergelijking: Open Meteo vs KMI vs Kaggle', fontsize=14)
    plt.xlabel('Datum')
    plt.ylabel('Radiation')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.7)
    
    # Opslaan
    plt.tight_layout()
    plt.savefig(output_path)
    print(f"Grafiek opgeslagen in: {output_path}")

if __name__ == "__main__":
    # Test-run pad
    create_weather_plot('weather_chart.png')