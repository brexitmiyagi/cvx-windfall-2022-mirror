# The cleanest LNG-lag test: Woodside's realised price for produced LNG ($/MMBtu) against Brent at
# different lags. Seven quarters I could read from its SEC 6-K quarterly reports (Q1 2025, Q1 2026 not
# found in the filings I pulled). Same lag definition as lng_lag.py.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
b = pd.read_csv(os.path.join(D, 'eia_brent_monthly.csv')).set_index('month').brent_avg
w = pd.read_csv(os.path.join(D, 'woodside_realised_prices.csv'))
def lagged(q, L):
    y, n = int(q[:4]), int(q[-1]); end = pd.Period(f'{y}-{3 * n:02d}', 'M') - L
    return float(b[[str(end - k) for k in range(3)]].mean())
for L in range(0, 8):
    x = np.array([lagged(q, L) for q in w.quarter]); y = w.lng_produced_usd_mmbtu.values
    s, a = np.polyfit(x, y, 1); r2 = np.corrcoef(x, y)[0, 1] ** 2
    print('lag %d months: LNG = %.2f + %.4f x Brent, r2 %.2f' % (L, a, s, r2))
print('oil and condensate vs Brent, no lag: r2 %.2f' % np.corrcoef([lagged(q, 0) for q in w.quarter], w.oil_condensate_usd_bbl)[0, 1] ** 2)
