import pandas as pd
import numpy as np

# --- KONFIGURATION ---
year = 2024
country = "Uruguay"
target_energy_kwh = 1100

dates = pd.date_range(start=f'{year}-01-01', end=f'{year}-12-31 23:00:00', freq='h')
df = pd.DataFrame(index=dates)
df['day_of_year'] = df.index.dayofyear
df['hour'] = df.index.hour

# --- 1. SAISONALITÄT ---
seasonal_factor = 1 + 0.25 * np.cos((df['day_of_year'] - 196) * 2 * np.pi / 365)

# --- 2. TAGESPROFIL ---
h = df['hour'].values
is_weekend = df.index.dayofweek >= 5

profile_weekday = 1.3 * np.exp(-((h - 7)**2) / 4) + 1.0 * np.exp(-((h - 19)**2) / 6)

profile_weekend = 0.9 * np.exp(-((h - 10)**2) / 8) + 1.1 * np.exp(-((h - 20)**2) / 8)

hourly_pattern = np.where(is_weekend, profile_weekend, profile_weekday)
hourly_pattern += 0.05

# --- 3. STOCHASTIK ---
np.random.seed(42)
noise = np.random.normal(1, 0.2, len(df))
noise = np.clip(noise, 0.5, 1.5)

# --- 4. BERECHNUNG & SKALIERUNG ---

raw_energy = hourly_pattern * seasonal_factor * noise

scaling_factor = target_energy_kwh / raw_energy.sum()

df['Verbrauch_kWh'] = raw_energy * scaling_factor
df['Verbrauch_kWh'] = df['Verbrauch_kWh'].round(4)

df[['Verbrauch_kWh']].to_csv('Warmwasser_Uruguay.csv', sep=';', decimal=',')

