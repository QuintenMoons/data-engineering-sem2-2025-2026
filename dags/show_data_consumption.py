import pandas as pd
import os

base_path = os.path.dirname(os.path.abspath(__file__))

# Laad het bestand
df = pd.read_csv(os.path.join(base_path, 'consumptie.csv'))

# Zet de data om naar een 'long' formaat zodat we makkelijk kunnen filteren
# We houden 'tijd' als index en maken van de rest van de kolommen rijen
df_long = df.melt(id_vars=['tijd'], var_name='kolom', value_name='waarde')

# Filter op waarden groter dan 20
df_filtered = df_long[df_long['waarde'] > 20]

# Sorteer op tijd voor een chronologisch overzicht
df_filtered = df_filtered.sort_values(by='tijd')

# Toon de eerste 10 resultaten
print(df_filtered.head(10))

# Sla de resultaten op naar een nieuw CSV-bestand
df_filtered.to_csv('waarden_groter_dan_20.csv', index=False)