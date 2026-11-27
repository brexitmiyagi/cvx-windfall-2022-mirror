# Chevron rose 15% in October and fell 10% in November. Was any of that Chevron?
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
p = pd.read_csv(os.path.join(D, 'sa_closes_oct_nov_2026.csv')).set_index('ticker')
p['october_pct'] = 100 * (p.close_2026_10_30 / p.close_2026_09_30 - 1)
p['november_pct'] = 100 * (p.close_2026_11_25 / p.close_2026_10_30 - 1)
print(p[['october_pct', 'november_pct']].round(1).to_string())
o = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
b0, b1, b2 = o[:'2026-09-30'].iloc[-1], o[:'2026-10-30'].iloc[-1], o[:'2026-11-24'].iloc[-1]
print('EIA Brent spot: 30 Sep $%.2f, 30 Oct $%.2f, 24 Nov $%.2f (November %.1f%%)' % (b0, b1, b2, 100 * (b2 / b1 - 1)))
