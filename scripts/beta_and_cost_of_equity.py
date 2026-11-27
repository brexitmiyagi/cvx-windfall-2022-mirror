# Beta of CVX against SPY on Seeking Alpha month-end closes (Oct 2021 to Oct 2026, 60 monthly returns),
# then cost of equity = 10-year Treasury on 25 Nov 2026 + beta x equity risk premium.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, '..', 'data', 'sa_month_end_closes_cvx_spy.csv'))
d = d[d.date <= '2026-10-30']
r = d[['cvx', 'spy']].pct_change().dropna()
beta = np.cov(r.cvx, r.spy)[0, 1] / r.spy.var(ddof=1)
t = pd.read_csv(os.path.join(HERE, '..', 'data', 'treasury_par_yields_2026.csv'))
rf = float(t[t.Date == '11/25/2026']['10 Yr'].iloc[0])
ERP = 4.41   # Damodaran implied ERP, same input as my Valero piece
print(f'monthly returns {len(r)}, beta {beta:.2f}; 10y {rf:.2f}%; cost of equity at measured beta {rf + beta*ERP:.2f}%, at beta 1.0 {rf + ERP:.2f}%')
print('note: closes are not dividend-adjusted, which nudges beta slightly')

# Raw betas drift back toward 1 over time, so I use the Blume adjustment (2/3 raw + 1/3) for the house rate.
adj = 0.67 * beta + 0.33
print(f'adjusted beta {adj:.3f}; house cost of equity {rf + adj*ERP:.2f}%')
print(f'with the 10-year-average cash yield premium (5.81%) instead of 4.41%: {rf + adj*5.81:.2f}%')
