import pandas as pd
import numpy as np

# --- KONFIGURATION ---
year = 2024
country = "Ghana"
target_energy_kwh = 200
t_target = 60.0
cp_water = 0.00116

dates = pd.date_range(start=f'{year}-01-01', end=f'{year}-12-31 23:00:00', freq='h')
df = pd.DataFrame(index=dates)
df['day_of_year'] = df.index.dayofyear
df['hour'] = df.index.hour

# --- 1. TEMPERATUREN ---
avg_temp = 27
amp_temp = 1.5
df['T_cold'] = avg_temp + amp_temp * np.cos((df['day_of_year'] - 60) * 2 * np.pi / 365)
df['Delta_T'] = t_target - df['T_cold']

# --- 2. VERBRAUCHSPROFIL ---
seasonal_behavior = 1 - 0.05 * np.cos((df['day_of_year'] - 230) * 2 * np.pi / 365)

h = df['hour'].values
is_weekend = df.index.dayofweek >= 5

profile_weekday = 1.3 * np.exp(-((h - 6)**2) / 3) + 1.0 * np.exp(-((h - 19)**2) / 5)
profile_weekend = 1.0 * np.exp(-((h - 8)**2) / 6) + 1.2 * np.exp(-((h - 20)**2) / 6)

hourly_pattern = np.where(is_weekend, profile_weekend, profile_weekday)
hourly_pattern += 0.05

np.random.seed(42)
noise = np.random.normal(1, 0.25, len(df))
noise = np.clip(noise, 0.5, 1.5)

# --- 3. BERECHNUNG & SKALIERUNG ---
raw_energy = hourly_pattern * seasonal_behavior * df['Delta_T'] * noise

scaling_factor = target_energy_kwh / raw_energy.sum()
df['Verbrauch_kWh'] = raw_energy * scaling_factor
df['Verbrauch_kWh'] = df['Verbrauch_kWh'].round(4)

df[['Verbrauch_kWh']].to_csv('Warmwasser_Ghana_200kWh.csv', sep=';', decimal=',')
