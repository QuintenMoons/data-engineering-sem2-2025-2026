import pandas as pd
import os

# Bepaal de mappenstructuur
# current_dir is de map waar dit script staat (waarschijnlijk 'dags')
current_dir = os.path.dirname(os.path.abspath(__file__))

# base_path is de hoofdmap (één niveau boven 'dags')
base_path = os.path.dirname(current_dir)

# Paden naar de bestanden
input_file = os.path.join(base_path, 'consumptie.csv')
output_file = os.path.join(base_path, 'consumptie_opgekuist_definitief.csv')

# Controleer of het bronbestand wel echt bestaat
if not os.path.exists(input_file):
    print(f"FOUT: Kan '{input_file}' niet vinden. Controleer of het bestand in de hoofdmap staat.")
else:
    # 1. Laad het originele bestand
    df = pd.read_csv(input_file)

    # 2. Selecteer alle numerieke kolommen
    numeric_cols = df.select_dtypes(include=['number']).columns

    # 3. STAP 1: Waardes boven 20 opkuisen (3 plaatsen opschuiven / delen door 1000)
    for col in numeric_cols:
        df.loc[df[col] > 20, col] = df[col] / 1000

    # 4. STAP 2: Waardes boven 2 opkuisen (2 plaatsen opschuiven / delen door 100)
    for col in numeric_cols:
        df.loc[df[col] > 2, col] = df[col] / 100

    # 5. STAP 3: Waardes boven 0.2 opkuisen (1 plaats opschuiven / delen door 10)
    for col in numeric_cols:
        df.loc[df[col] > 0.2, col] = df[col] / 10

    # 6. STAP 4: Negatieve getallen positief maken (Absolute waarde)
    # Verandert bijv. -0.0092857... naar 0.0092857...
    df[numeric_cols] = df[numeric_cols].abs()

    # 7. Sla het resultaat op in de hoofdmap
    df.to_csv(output_file, index=False)

    print(f"Succes! Het opgekuiste bestand is opgeslagen als: {output_file}")
    
    # Optioneel: Toon de hoogste waarde ter controle (moet nu rond de 0.2 of lager liggen)
    print("\nMaximale waarden na bewerking:")
    print(df[numeric_cols].max())