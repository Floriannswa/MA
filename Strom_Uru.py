import pandas as pd
import numpy as np

# --- KONFIGURATION ---
TARGET_TOTAL_KWH = 2980.0  # Zielwert
YEAR = 2023
dates = pd.date_range(start=f'{YEAR}-01-01', end=f'{YEAR}-12-31 23:00:00', freq='h')

# --- SAISONALITÄT ---
doy = np.arange(1, 367)
x_points = [1, 15, 45, 74, 105, 135, 155, 166, 196, 227, 258, 288, 319, 349, 365]
# Wahrscheinlichkeiten (Sommer=Dez-März, Winter=Juni-Sept)
y_cool = [0.4, 0.4, 0.35, 0.2, 0.05, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.05, 0.2, 0.35, 0.4]
y_heat = [0.0, 0.0, 0.0, 0.0, 0.15, 0.3, 0.65, 0.8, 0.85, 0.8, 0.4, 0.1, 0.0, 0.0, 0.0]
daily_cool_prob = np.interp(doy, x_points, y_cool)
daily_heat_prob = np.interp(doy, x_points, y_heat)

# --- SIMULATION ---
consumption = []
np.random.seed(42)

for date in dates:
    day_idx = date.dayofyear - 1
    if day_idx >= 365: day_idx = 364
    hour = date.hour
    is_weekend = date.weekday() >= 5
    p_heat, p_cool = daily_heat_prob[day_idx], daily_cool_prob[day_idx]
    load = np.random.normal(0.08, 0.01)

    # Tageszeiten
    if 6 <= hour <= 9:
        if np.random.random() < (0.3 if is_weekend else 0.5): load += np.random.uniform(0.4, 1.0)
    if 11 <= hour <= 14:
        if np.random.random() < 0.4: load += np.random.uniform(0.6, 1.2)
    if 18 <= hour <= 23:
        load += 0.15
        if np.random.random() < 0.6: load += np.random.uniform(0.4, 1.5)

    # Saisonale Lasten mit Kühlung und Heizung
    if p_cool > 0.01 and (13 <= hour <= 21):
        if np.random.random() < p_cool: load += np.random.uniform(0.8, 1.4)
    if p_heat > 0.01:
        if (6 <= hour <= 8) or (17 <= hour <= 23):
            if np.random.random() < p_heat: load += np.random.uniform(1.0, 2.2)
        if 0 <= hour <= 5 and np.random.random() < (p_heat * 0.3): load += 0.5

    consumption.append(max(0.01, load))

# --- 4. SPEICHERN ---
df = pd.DataFrame({'timestamp': dates, 'stromverbrauch_kwh': consumption})
scale_factor = TARGET_TOTAL_KWH / df['stromverbrauch_kwh'].sum()
df['stromverbrauch_kwh'] = (df['stromverbrauch_kwh'] * scale_factor).round(3)

# Als CSV speichern
df.to_csv('Uruguay_Strom.csv', index=False, sep=';', decimal=',')
print("Datei erstellt!")