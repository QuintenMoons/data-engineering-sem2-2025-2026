import pandas as pd
import matplotlib.pyplot as plt
import os
import numpy as np

def plot_final_dashboard_v3():
    # Bepaal het pad naar de map waar dit script staat
    base_path = os.path.dirname(os.path.abspath(__file__))
    
    try:
        # 1. Bestanden inladen (Met de allernieuwste opgekuiste consumptie data v3)
        df_cons = pd.read_csv(os.path.join(base_path, 'consumptie_opgekuist_definitief.csv'), parse_dates=['tijd'])
        df_prod = pd.read_csv(os.path.join(base_path, 'wind-new.csv'), parse_dates=['tijd'])
        df_wind_speed = pd.read_csv(os.path.join(base_path, 'v_wind_alles_compleet.csv'), parse_dates=['tijdstip'])
        
        # Kolomnamen universeel opschonen
        for df in [df_cons, df_prod, df_wind_speed]:
            df.columns = [c.strip().replace(' ', '_').lower() for c in df.columns]
            
        # Sorteren op tijd om een correcte tijdsas te garanderen
        df_cons = df_cons.sort_values('tijd')
        df_prod = df_prod.sort_values('tijd')
        df_wind_speed = df_wind_speed.sort_values('tijdstip')
        
    except Exception as e:
        print(f"Fout bij laden bestanden: {e}")
        return

    # 2. Nulwaarden verbergen (zodat lijnen stoppen bij 0)
    df_cons = df_cons.replace(0, np.nan)
    df_prod = df_prod.replace(0, np.nan)
    df_wind_speed = df_wind_speed.replace(0, np.nan)

    # 3. Grafieken maken
    fig, axes = plt.subplots(3, 1, figsize=(16, 22))
    plt.subplots_adjust(hspace=0.4)

    # Instelling voor de trendlijn (voor de onderste 2 grafieken)
    window_size = 24 * 7 

    # --- Plot 1: Consumptie (ALLEEN RUWE DATA) ---
    # Kleuren: RoyalBlue en Crimson voor optimale zichtbaarheid
    axes[0].plot(df_cons['tijd'], df_cons['kaggle_prive'], color='royalblue', linewidth=1, label='Prive Kaggle Data')
    axes[0].plot(df_cons['tijd'], df_cons['kaggle_openbaar'], color='crimson', linewidth=1, label='Openbare Kaggle Data')
    
    axes[0].set_title('Energie Consumptie (Kaggle Data v3)', fontsize=16, fontweight='bold')
    axes[0].set_ylabel('Waarde')
    axes[0].legend(loc='upper left')
    axes[0].grid(True, linestyle='--', alpha=0.5)

    # --- Plot 2: Productie (Ongewijzigd: Ruw + Trend) ---
    axes[1].plot(df_prod['tijd'], df_prod['vlaanderen_zon_kwh'], color='orange', alpha=0.2, label='Zon (Raw)')
    axes[1].plot(df_prod['tijd'], df_prod['vlaanderen_wind_kwh'], color='green', alpha=0.2, label='Wind (Raw)')
    
    axes[1].plot(df_prod['tijd'], df_prod['vlaanderen_zon_kwh'].rolling(window=window_size, center=True).mean(), 
                 color='darkorange', linewidth=2, label='Zon Trend')
    axes[1].plot(df_prod['tijd'], df_prod['vlaanderen_wind_kwh'].rolling(window=window_size, center=True).mean(), 
                 color='darkgreen', linewidth=2, label='Wind Trend')

    axes[1].set_title('Energie Productie Vlaanderen (kWh)', fontsize=16, fontweight='bold')
    axes[1].set_ylabel('kWh')
    axes[1].legend(loc='upper left', ncol=2)
    axes[1].grid(True, linestyle='--', alpha=0.5)

    # --- Plot 3: Windsnelheid (Ongewijzigd: Ruw + Trend) ---
    df_recent_wind = df_wind_speed[df_wind_speed['tijdstip'] >= '2024-01-01']
    axes[2].plot(df_recent_wind['tijdstip'], df_recent_wind['wind_ecmwf_2026'], color='purple', alpha=0.3, label='ECMWF 2026')
    axes[2].plot(df_recent_wind['tijdstip'], df_recent_wind['wind_ecmwf_2026'].rolling(window=window_size, center=True).mean(), 
                 color='indigo', linewidth=2, label='Wind Trend')
    
    axes[2].set_title('Windsnelheid Voorspelling (Vanaf 2024)', fontsize=16, fontweight='bold')
    axes[2].set_ylabel('m/s')
    axes[2].set_xlabel('Datum')
    axes[2].legend()
    axes[2].grid(True, linestyle='--', alpha=0.5)

    # Opslaan
    output_file = os.path.join(base_path, 'dashboard_v5_finaal9.png')
    plt.tight_layout()
    plt.savefig(output_file)
    print(f"Het finale dashboard is opgeslagen als: {output_file}")

if __name__ == "__main__":
    plot_final_dashboard_v3()