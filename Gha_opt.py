import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Parameter für die Simulation
STROMPREIS_BEZUG = 0.12
EINSPEISEVERGUETUNG = 0.00  # Keine Vergütung am Jahresende
JAHRE = 20
ANLAGEN_GROESSEN = [0, 2, 4, 6, 10]  # Plotgrößen
MAX_TEST_KWP = 15  # Bis zu dieser Größe wird das Optimum gesucht
INVEST_PRO_KWP = 600
JAHR_KOSTEN_PRO_KWP = 50

# Daten einlesen
df = pd.read_csv('Ghana_Verbrauch.csv', sep=';')
df.columns = ['timestamp', 'stromverbrauch_kwh', 'pv_erzeugung', 'warmwasser_kwh']

for col in ['stromverbrauch_kwh', 'pv_erzeugung', 'warmwasser_kwh']:
    if df[col].dtype == 'object':
        df[col] = df[col].astype(str).str.replace(',', '.').astype(float)

df['gesamtverbrauch_kwh'] = df['stromverbrauch_kwh'] + df['warmwasser_kwh']
gesamtverbrauch_jahr = df['gesamtverbrauch_kwh'].sum()

# Referenzkosten ohne PV
kosten_0_jahr = gesamtverbrauch_jahr * STROMPREIS_BEZUG
kum_kosten_0_20j = kosten_0_jahr * JAHRE

# OPTIMUM BERECHNEN
beste_ersparnis = -float('inf')
optimale_groesse = 0

for test_groesse in range(1, MAX_TEST_KWP + 1):
    pv_kwh = (df['pv_erzeugung'] / 1000.0) * (test_groesse / 10.0)
    gesamt_pv_jahr = pv_kwh.sum()

    # Net-Metering Logik: Netz ist 100% Batterie über das Jahr
    gesamt_eigen_jahr = min(gesamtverbrauch_jahr, gesamt_pv_jahr)
    netzbezug_jahr = gesamtverbrauch_jahr - gesamt_eigen_jahr
    netzeinspeisung_jahr = gesamt_pv_jahr - gesamt_eigen_jahr

    kosten_bezug = netzbezug_jahr * STROMPREIS_BEZUG
    erloese_einspeisung = netzeinspeisung_jahr * EINSPEISEVERGUETUNG
    jahreskosten_pv = kosten_bezug - erloese_einspeisung + (JAHR_KOSTEN_PRO_KWP * test_groesse)

    kum_kosten_pv_20j = (INVEST_PRO_KWP * test_groesse) + (jahreskosten_pv * JAHRE)
    ersparnis_20j = kum_kosten_0_20j - kum_kosten_pv_20j

    if ersparnis_20j > beste_ersparnis:
        beste_ersparnis = ersparnis_20j
        optimale_groesse = test_groesse

# KENNZAHLEN FÜR 2 kWp, 10 kWp UND OPTIMUM BERECHNEN
auswahl_groessen = sorted(list(set([2, 10, optimale_groesse])))
kennzahlen_text = "Net-Metering Kennzahlen (20 J.):\n"

print("\n" + "=" * 60)
print(" DETAILLIERTE KENNZAHLEN (GHANA NET-METERING)")
print("=" * 60)

for groesse in auswahl_groessen:
    pv_kwh = (df['pv_erzeugung'] / 1000.0) * (groesse / 10.0)
    gesamt_pv_jahr = pv_kwh.sum()

    gesamt_eigen_jahr = min(gesamtverbrauch_jahr, gesamt_pv_jahr)
    netzbezug_jahr = gesamtverbrauch_jahr - gesamt_eigen_jahr
    netzeinspeisung_jahr = gesamt_pv_jahr - gesamt_eigen_jahr

    kosten_bezug = netzbezug_jahr * STROMPREIS_BEZUG
    erloese_einspeisung = netzeinspeisung_jahr * EINSPEISEVERGUETUNG
    jahreskosten_pv = kosten_bezug - erloese_einspeisung + (JAHR_KOSTEN_PRO_KWP * groesse)
    investition = INVEST_PRO_KWP * groesse

    # KPIs berechnen
    ersparnis_20j = kum_kosten_0_20j - (investition + (jahreskosten_pv * JAHRE))

    eigenverbrauchsquote = (gesamt_eigen_jahr / gesamt_pv_jahr) * 100 if gesamt_pv_jahr > 0 else 0
    autarkiegrad = (gesamt_eigen_jahr / gesamtverbrauch_jahr) * 100 if gesamtverbrauch_jahr > 0 else 0

    ersparnis_pro_jahr = kosten_0_jahr - jahreskosten_pv
    amortisation = (investition / ersparnis_pro_jahr) if ersparnis_pro_jahr > 0 else float('inf')

    # Ausgabe Terminal
    ist_opt = " (OPTIMUM)" if groesse == optimale_groesse else ""
    print(f"--- Anlage: {groesse} kWp{ist_opt} ---")
    print(f"Gewinn:               {ersparnis_20j:.2f} €")
    print(f"Amortisationszeit:    {amortisation:.1f} Jahre")
    print(f"Eigenverbrauchsquote: {eigenverbrauchsquote:.1f} % (dank Net-Metering fast 100% solange PV < Verbrauch)")
    print(f"Autarkiegrad:         {autarkiegrad:.1f} % (gedeckter Anteil des Verbrauchs)\n")

    kennzahlen_text += f"\n{groesse} kWp{ist_opt}:\n"
    kennzahlen_text += f"• Gewinn: {ersparnis_20j:,.0f} € | Amort.: {amortisation:.1f} J.\n".replace(',', '.')
    kennzahlen_text += f"• Eigenverbrauch: {eigenverbrauchsquote:.1f} % | Autarkie: {autarkiegrad:.1f} %\n"

# PLOT ERSTELLEN
jahres_array = np.arange(0, JAHRE + 1)
plt.figure(figsize=(13, 8))
kum_kosten_0 = jahres_array * kosten_0_jahr
farben = {2: '#2ecc71', 4: '#3498db', 6: '#9b59b6', 10: '#e67e22'}

# Referenzlinie (0 kWp)
plt.plot(jahres_array, kum_kosten_0, color='black', linestyle='--', linewidth=2.5, label="Ohne PV (Referenz)", zorder=2)

for groesse in ANLAGEN_GROESSEN:
    if groesse == 0: continue

    pv_kwh = (df['pv_erzeugung'] / 1000.0) * (groesse / 10.0)
    gesamt_pv_jahr = pv_kwh.sum()

    gesamt_eigen_jahr = min(gesamtverbrauch_jahr, gesamt_pv_jahr)
    netzbezug_jahr = gesamtverbrauch_jahr - gesamt_eigen_jahr
    netzeinspeisung_jahr = gesamt_pv_jahr - gesamt_eigen_jahr

    jahreskosten_pv = (netzbezug_jahr * STROMPREIS_BEZUG) - (netzeinspeisung_jahr * EINSPEISEVERGUETUNG) + (
                JAHR_KOSTEN_PRO_KWP * groesse)
    investition = INVEST_PRO_KWP * groesse
    kumulierte_kosten = investition + (jahres_array * jahreskosten_pv)

    farbe = farben.get(groesse, None)
    line, = plt.plot(jahres_array, kumulierte_kosten, label=f"PV-Anlage {groesse} kWp", linewidth=2, color=farbe)

    # Schnittpunkte markieren
    ersparnis_pro_jahr = kosten_0_jahr - jahreskosten_pv
    if ersparnis_pro_jahr > 0:
        amort_jahr = investition / ersparnis_pro_jahr
        if amort_jahr <= JAHRE:
            y_amort = amort_jahr * kosten_0_jahr
            plt.scatter(amort_jahr, y_amort, color=line.get_color(), s=100, edgecolors='white', zorder=10)
            plt.annotate(f'{amort_jahr:.1f} J.', (amort_jahr, y_amort),
                         textcoords="offset points", xytext=(0, 12), ha='center',
                         fontsize=10, fontweight='bold', color=line.get_color())

plt.title('Wirtschaftlichkeitsanalyse (Ghana Net-Metering): Gesamtkosten über 20 Jahre', fontsize=15, pad=20)
plt.xlabel('Jahre ab Installation', fontsize=12)
plt.ylabel('Kumulierte Gesamtkosten (Anschaffung + laufende Kosten) in €', fontsize=12)
plt.grid(True, linestyle=':', alpha=0.6)
plt.legend(loc='upper left', frameon=True, shadow=True, fontsize=11)
plt.xlim(0, JAHRE)
plt.ylim(0, max(kum_kosten_0) * 1.1)
plt.xticks(jahres_array)
plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: format(int(x), ',').replace(',', '.') + ' €'))

plt.tight_layout()
plt.savefig('wirtschaftlichkeit_linienplot_Gha.png', dpi=300)
print("-" * 60)
print("Grafik wurde als 'wirtschaftlichkeit_linienplot_Gha.png' gespeichert.")