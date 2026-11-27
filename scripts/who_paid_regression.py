# Who carried the premium, tested properly. If product prices rise one-for-one with the physical
# premium, the margin over spot crude is unchanged and fuel buyers carry it; if not, refiners do.
# Monthly 2015-2026: NY Harbor product basket (half gasoline, half ULSD, EIA spot, $/bbl) minus the
# ICE Brent front month, regressed on the EIA-spot-minus-front-month gap. Pass-through = the slope:
# 1 = products rose with the premium, 0 = they didn't. First differences remove slow crack trends.
# NY Harbor is an Atlantic Basin product market supplied partly from Europe; EIA has no free ARA series.
import os, numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
e = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_nyh.csv'), parse_dates=['date']).dropna(subset=['DGASNYH', 'DDFUELNYH', 'DCOILBRENTEU'])
e['prod'] = 42 * (e.DGASNYH + e.DDFUELNYH) / 2
mth = e.groupby(e.date.dt.strftime('%Y-%m')).agg(prod=('prod', 'mean'), spot=('DCOILBRENTEU', 'mean'))
fut = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_monthly.csv')).set_index('month').co1_avg
mth = mth.join(fut.rename('fut')).dropna()
mth['crack_fut'] = mth['prod'] - mth.fut; mth['gap'] = mth.spot - mth.fut
def reg(y, x, label):
    X = np.column_stack([np.ones(len(x)), x]); b, *_ = np.linalg.lstsq(X, y, rcond=None); e_ = y - X @ b; df = len(y) - 2
    se = np.sqrt(e_ @ e_ / df * np.linalg.inv(X.T @ X)[1, 1]); h = stats.t.ppf(0.975, df) * se
    print('  %-46s pass-through %.2f (95%% interval %.2f to %.2f), %d months' % (label, b[1], b[1] - h, b[1] + h, len(y)))
print('Product margin over the front month vs the spot-minus-front-month gap (NY Harbor basket):')
reg(mth.crack_fut.values, mth.gap.values, 'levels, 2015-2026')
d = mth.diff().dropna()
reg(d.crack_fut.values, d.gap.values, 'monthly changes, 2015-2026')
reg(d.loc['2022-01':].crack_fut.values, d.loc['2022-01':].gap.values, 'monthly changes, 2022-2026')
reg(d.loc[:'2021-12'].crack_fut.values, d.loc[:'2021-12'].gap.values, 'monthly changes, 2015-2021')
