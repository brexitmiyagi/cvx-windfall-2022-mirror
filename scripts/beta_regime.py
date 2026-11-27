# Is Chevron's low beta a regime or noise? Rolling 36-month and 60-month betas against SPY
# on Seeking Alpha month-end total-return closes, plus the same for Exxon and ConocoPhillips,
# and the share of Chevron's monthly variance explained by Brent vs by SPY.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
px = pd.read_csv(os.path.join(D, 'sa_month_end_total_return_us_majors.csv')).pivot(index='month', columns='ticker', values='total_return_close')
r = px.pct_change().dropna()
oil = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent'])
oil['month'] = oil.date.dt.strftime('%Y-%m')
b = oil.groupby('month').brent.last().pct_change()
r['BRENT'] = b.reindex(r.index)
def beta(x, y): return np.cov(x, y)[0, 1] / np.var(y, ddof=1)
out = []
for end in r.index[35:]:
    w = r.loc[:end].tail(36)
    out.append(dict(month=end, cvx=beta(w.CVX, w.SPY), xom=beta(w.XOM, w.SPY), cop=beta(w.COP, w.SPY),
                    corr_cvx_spy=w.CVX.corr(w.SPY), corr_cvx_brent=w.CVX.corr(w.BRENT), corr_spy_brent=w.SPY.corr(w.BRENT)))
o = pd.DataFrame(out).set_index('month')
o.round(3).to_csv(os.path.join(HERE, '..', 'results', 'rolling_betas.csv'))
for m in ['2015-12', '2018-12', '2020-12', '2022-12', '2024-12', '2025-12', '2026-10']:
    x = o.loc[m]
    print(f'{m}: 36m beta CVX {x.cvx:.2f}, XOM {x.xom:.2f}, COP {x.cop:.2f}; corr CVX-SPY {x.corr_cvx_spy:.2f}, CVX-Brent {x.corr_cvx_brent:.2f}, SPY-Brent {x.corr_spy_brent:.2f}')
print('36m beta range for CVX: low %.2f (%s), high %.2f (%s)' % (o.cvx.min(), o.cvx.idxmin(), o.cvx.max(), o.cvx.idxmax()))
w = r.loc['2021-11':'2026-10']
print('60 months to Oct 2026 on total-return closes: CVX beta %.2f, Blume-adjusted %.2f' % (beta(w.CVX, w.SPY), 0.67 * beta(w.CVX, w.SPY) + 0.33))
w = r.loc['2011-01':'2026-10']
print('whole sample 2011-2026: CVX beta %.2f' % beta(w.CVX, w.SPY))
