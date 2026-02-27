import pandas as pd
import numpy as np

# --- KONFIGURATION ---
TARGET_TOTAL_KWH = 3900.0
YEAR = 2023
dates = pd.date_range(start=f'{YEAR}-01-01', end=f'{YEAR}-12-31 23:00:00', freq='h')

# --- SAISONALITÄT ---
doy = dates.dayofyear
seasonal_wave = 1.0 + 0.35 * np.cos((doy - 20) / 365 * 2 * np.pi)

# --- SIMULATION ---
consumption = []
np.random.seed(42)

for i, date in enumerate(dates):
    hour = date.hour
    month = date.month
    is_weekend = date.weekday() >= 5
    s_factor = seasonal_wave[i]

    # 1. BASISLAST & HEIZUNGSPUMPEN
    base_load = 0.12
    if s_factor > 1.1:
        base_load += 0.08

    load = np.random.normal(base_load, 0.01)

    if 6 <= hour <= 8:
        if s_factor > 1.1:
            load += 0.15
        elif np.random.random() < 0.3:
            load += 0.1

    sunset_hour = 21 if s_factor < 0.9 else 17
    if hour >= sunset_hour and hour <= 23:
        load += 0.2

    if (11 <= hour <= 13) or (18 <= hour <= 20):
        # Basis-Wahrscheinlichkeit 30%, im Winter * 1.2
        prob_cook = 0.3 * s_factor
        if np.random.random() < prob_cook:
            load += np.random.uniform(0.8, 2.0)

    if 9 <= hour <= 18:
        prob_dryer = 0.05 * s_factor
        if is_weekend: prob_dryer *= 2

        if np.random.random() < prob_dryer:
            load += np.random.uniform(1.5, 2.5)

    if 19 <= hour <= 23:
        load += 0.15
        if np.random.random() < (0.5 * s_factor):
            load += 0.2

    # Keine negativen Werte
    final_load = max(0.05, load)
    consumption.append(final_load)

# --- DATAFRAME & SKALIERUNG ---
df = pd.DataFrame({'timestamp': dates, 'stromverbrauch_kwh': consumption})

# Skalieren
current_total = df['stromverbrauch_kwh'].sum()
scale_factor = TARGET_TOTAL_KWH / current_total
df['stromverbrauch_kwh'] = df['stromverbrauch_kwh'] * scale_factor
df['stromverbrauch_kwh'] = df['stromverbrauch_kwh'].round(3)

# Als CSV speichern
df.to_csv('Ger_Strom.csv', index=False, sep=';', decimal=',')
print("Datei erstellt!")
