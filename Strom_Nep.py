import pandas as pd
import numpy as np

# --- KONFIGURATION ---
TARGET_TOTAL_KWH = 750.0  # Zielwert für Nepal (erhöht auf 750 kWh)
YEAR = 2023
dates = pd.date_range(start=f'{YEAR}-01-01', end=f'{YEAR}-12-31 23:00:00', freq='h')

# --- SAISONALITÄT (Nepal) ---
doy = np.arange(1, 367)
x_points = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335, 365]
# Wahrscheinlichkeiten
y_cool = [0.0, 0.05, 0.2, 0.5, 0.8, 0.9, 0.9, 0.85, 0.7, 0.3, 0.05, 0.0, 0.0]
y_winter = [0.9, 0.7, 0.4, 0.1, 0.0, 0.0, 0.0, 0.0, 0.1, 0.3, 0.7, 0.9, 0.9]
daily_cool_prob = np.interp(doy, x_points, y_cool)
daily_winter_prob = np.interp(doy, x_points, y_winter)

# --- SIMULATION ---
consumption = []
np.random.seed(42)

for date in dates:
    day_idx = date.dayofyear - 1
    if day_idx >= 366: day_idx = 365
    hour = date.hour
    is_weekend = date.weekday() >= 5
    p_cool = daily_cool_prob[day_idx]
    p_winter = daily_winter_prob[day_idx]

    # 1. BASISLAST
    load = np.random.normal(0.03, 0.005)

    # Tageszeiten
    if 6 <= hour <= 8:
        if np.random.random() < 0.45:
            load += np.random.uniform(0.3, 0.8)

        if p_winter > 0.6 and hour <= 7:
            load += 0.06

    if 9 <= hour <= 16:
        if is_weekend:
            if np.random.random() < 0.3:
                load += 0.08
        else:
            load += 0.01

    if 18 <= hour <= 21:
        load += 0.06

        if np.random.random() < 0.5:
            load += np.random.uniform(0.3, 0.8)

        if np.random.random() < 0.6:
            load += 0.1

        if p_winter > 0.3:
            if np.random.random() < p_winter * 0.5:
                load += 0.2

    # 3. SAISONALE KÜHLUNG (Sommer)
    if p_cool > 0.2:
        if (18 <= hour <= 23) or (0 <= hour <= 5):
            if np.random.random() < p_cool * 0.6:
                load += 0.06

    final_load = max(0.01, load)
    consumption.append(final_load)

# --- DATAFRAME ERSTELLEN & SKALIEREN ---
df = pd.DataFrame({'timestamp': dates, 'stromverbrauch_kwh': consumption})

# Skalieren
current_total = df['stromverbrauch_kwh'].sum()
scale_factor = TARGET_TOTAL_KWH / current_total
df['stromverbrauch_kwh'] = df['stromverbrauch_kwh'] * scale_factor
df['stromverbrauch_kwh'] = df['stromverbrauch_kwh'].round(4)

# Als CSV speichern
df.to_csv('Nepal_Strom.csv', index=False, sep=';', decimal=',')
print("Datei erstellt!")