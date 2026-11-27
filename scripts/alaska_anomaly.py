# ConocoPhillips' Alaska crude looked like it sold $8.68 above the Alaska North Slope marker in Q3 2026
# (BP's 6-K marker). Here I check it against a second, independent ANS price: the Alaska Department of
# Revenue's ANS West Coast average spot price (the state's tax prevailing value), monthly.
# Then I ask whether ANS itself moves with physical Brent, which would explain ConocoPhillips' Alaska weight.
import os, numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
ans = pd.read_csv(os.path.join(D, 'alaska_dor_ans_west_coast_monthly.csv')).set_index('month').ans_west_coast_usd_bbl
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
spot = eia.groupby(eia.index.strftime('%Y-%m')).mean()
fut = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_monthly.csv')).set_index('month').co1_avg
qm = lambda s, q: float(s[[f'{q[:4]}-{m:02d}' for m in range(3 * int(q[-1]) - 2, 3 * int(q[-1]) + 1)]].mean())
c = pd.concat([pd.read_csv(os.path.join(D, f)) for f in ('peer_realised_liquids_quarterly.csv', 'peer_realised_liquids_quarterly_2021_2022.csv')])
c = c[(c.company == 'ConocoPhillips') & (c.series == 'Alaska crude')].sort_values('quarter')
bp = pd.read_csv(os.path.join(D, 'bp_marker_prices_ans_brent.csv')).set_index('quarter')
print('ConocoPhillips Alaska crude vs two ANS prices, $/bbl')
for r in c.itertuples():
    a = qm(ans, r.quarter); b = bp.ans_bp.get(r.quarter, np.nan)
    print('  %s  COP %.2f | Alaska DOR ANS West Coast %.2f (COP %+.2f) | BP ANS marker %s' % (r.quarter, r.realised_usd_bbl, a, r.realised_usd_bbl - a,
          '' if np.isnan(b) else '%.2f (COP %+.2f)' % (b, r.realised_usd_bbl - b)))
d = np.array([r.realised_usd_bbl - qm(ans, r.quarter) for r in c.itertuples()])
print('  COP minus ANS West Coast: mean %+.2f, sd %.2f over %d quarters' % (d.mean(), d.std(ddof=1), len(d)))
q3 = ans[['2026-07', '2026-08', '2026-09']]
print('  Q3 2026 ANS by month: %s; a September-heavy cargo schedule moves the quarter a lot' % ', '.join('%.2f' % x for x in q3))

# Does ANS itself carry the physical premium? Monthly, 2015 to the latest month, same spec as the Dated weight.
m = pd.DataFrame({'ans': ans, 'spot': spot, 'fut': fut}).dropna()
m = m[m.index >= '2015-01']; y = m.ans - m.fut; x = m.spot - m.fut
X = np.column_stack([np.ones(len(m)), x]); b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b; df = len(m) - 2
se = np.sqrt(e @ e / df * np.linalg.inv(X.T @ X)[1, 1])
print('\nANS West Coast Dated weight, monthly %s to %s: %.2f (+/-%.2f, %d months)' % (m.index[0], m.index[-1], b[1], stats.t.ppf(0.975, df) * se, len(m)))
for lo, hi in (('2015-01', '2021-12'), ('2022-01', '2026-12')):
    s = m[(m.index >= lo) & (m.index <= hi)]; y2 = s.ans - s.fut; x2 = s.spot - s.fut
    X2 = np.column_stack([np.ones(len(s)), x2]); b2, *_ = np.linalg.lstsq(X2, y2, rcond=None); e2 = y2 - X2 @ b2
    se2 = np.sqrt(e2 @ e2 / (len(s) - 2) * np.linalg.inv(X2.T @ X2)[1, 1])
    print('  %s to %s: %.2f (+/-%.2f, %d months)' % (lo, hi, b2[1], stats.t.ppf(0.975, len(s) - 2) * se2, len(s)))
print('  ANS minus EIA Brent spot, 2026 by month: ' + ', '.join('%s %+.2f' % (k[5:], ans[k] - spot[k]) for k in ans.index if k.startswith('2026') and k in spot.index))
