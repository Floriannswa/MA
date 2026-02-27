import pandas as pd
import numpy as np

# --- KONFIGURATION ---
TARGET_TOTAL_KWH = 1200.0
YEAR = 2023
dates = pd.date_range(start=f'{YEAR}-01-01', end=f'{YEAR}-12-31 23:00:00', freq='h')

# --- SAISONALITÄT ---
doy = np.arange(1, 367)
x_points = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335, 365]
# Wahrscheinlichkeit
y_cool = [0.8, 0.95, 0.95, 0.85, 0.75, 0.6, 0.4, 0.3, 0.5, 0.65, 0.8, 0.85, 0.8]
y_heat = [0.0] * 13
daily_cool_prob = np.interp(doy, x_points, y_cool)
daily_heat_prob = np.zeros(366)

# --- SIMULATION ---
consumption = []
np.random.seed(42)

for date in dates:
    day_idx = date.dayofyear - 1
    if day_idx >= 366: day_idx = 365
    hour = date.hour
    is_weekend = date.weekday() >= 5
    p_cool = daily_cool_prob[day_idx]

    # 1. BASISLAST
    load = np.random.normal(0.05, 0.005)

    # 2. TAGESPROFIL
    if 5 <= hour <= 8:
        if np.random.random() < 0.6:
            load += np.random.uniform(0.1, 0.3)  # Licht, Radio, Wasserkocher

    if 11 <= hour <= 14:
        if np.random.random() < 0.3:
            load += np.random.uniform(0.2, 0.5)  # Kleines Kochen/Lüften

    if 18 <= hour <= 22:
        load += 0.1
        if np.random.random() < 0.7:
            load += np.random.uniform(0.15, 0.6)

    # 3. SAISONALE ZUSATZLAST

    if (22 <= hour <= 23) or (0 <= hour <= 5):
        if np.random.random() < p_cool:
            load += np.random.uniform(0.04, 0.1)

    if is_weekend and (12 <= hour <= 17):
        if np.random.random() < p_cool:
            load += np.random.uniform(0.04, 0.1)

    final_load = max(0.01, load)
    consumption.append(final_load)

# --- DATAFRAME ERSTELLEN & SKALIEREN ---
df = pd.DataFrame({'timestamp': dates, 'stromverbrauch_kwh': consumption})

# Skalieren auf exakt den Zielwert
current_total = df['stromverbrauch_kwh'].sum()
scale_factor = TARGET_TOTAL_KWH / current_total
df['stromverbrauch_kwh'] = df['stromverbrauch_kwh'] * scale_factor
df['stromverbrauch_kwh'] = df['stromverbrauch_kwh'].round(4)

# Als CSV speichern
df.to_csv('Ghana_Strom.csv', index=False, sep=';', decimal=',')
print("Datei erstellt!")