# Chevron adjusted earnings vs Brent and the NY Harbor 2-1-1 crack, quarterly 2023Q1-2026Q3.
# For 2026 I strip out the timing effects Chevron reports separately (derivative and LIFO timing),
# because they are a pricing artifact, not earning power. Earlier quarters don't break them out.
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from brent_futures_quarterly import quarter as fut_q
d = pd.read_csv(os.path.join(HERE, '..', 'data', 'chevron_quarterly_segments.csv'))
timing = {'2026Q1': -2940.0, '2026Q2': 1540.0, '2026Q3': -1580.0}   # Q3 and YTD from the Q3 release; Q1 = YTD - Q2 - Q3
d = d.dropna(subset=['adj']).copy()
d['adj_x'] = d.adj - d.q.map(timing).fillna(0)
d['hess'] = (d.q >= '2025Q3').astype(int)
d['fut'] = [fut_q(x) for x in d.q]
BRENT_SERIES = os.environ.get('BRENT_SERIES', 'spot')   # spot is the base; 'futures' for the check
d['b'] = d.fut if BRENT_SERIES == 'futures' else d.brent
X = np.column_stack([np.ones(len(d)), d.b, d.ny211, d.hess])
co, *_ = np.linalg.lstsq(X, d.adj_x, rcond=None)
res = d.adj_x - X @ co
sd = np.sqrt((res**2).sum() / (len(d) - 4))
r2 = 1 - (res**2).sum() / ((d.adj_x - d.adj_x.mean())**2).sum()
print('quarterly fit ($m): const %.0f, per $1 Brent %.1f, per $1 crack %.1f, post-Hess %.0f' % tuple(co))
print('annualised: $%.0fm per $1 Brent, $%.0fm per $1 crack; r2 %.2f; residual sd $%.0fm/qtr' % (co[1]*4, co[2]*4, r2, sd))
def annual(brent, crack, shares_m, hess=1):
    q = co[0] + co[1]*brent + co[2]*crack + co[3]*hess
    return 4*q, 4*q/shares_m
SH = 1965.42  # shares outstanding 30 Sep 2026 (10-Q cover)
for lab, b, c, sh in [('2027 at strip', 83.58, 44.75, SH*0.973), ('2028 at strip', 73.89, 35.25, SH*0.973**2),
                      ('2025 check', 68.06 if BRENT_SERIES == 'futures' else 68.65, 25.65, 1960), ('flat $70/$30', 70, 30, SH*0.973**2)]:
    e, eps = annual(b, c, sh)
    print('%-15s Brent %.2f crack %.2f -> earnings $%.1fbn, EPS $%.2f' % (lab, b, c, e/1000, eps))
d[['q','adj','adj_x','b','ny211']].assign(fit=(X@co).round()).to_csv(os.path.join(HERE,'..','results','earnings_fit.csv'), index=False)
pd.Series(co, index=['const','brent','crack','hess']).to_csv(os.path.join(HERE,'..','results','earnings_coefs.csv'))
# Brent needed to hit consensus with the strip cracks
for yr, c, sh, cons in [(2027, 44.75, SH*0.973, 16.50), (2028, 35.25, SH*0.973**2, 13.13)]:
    b = (cons*sh/4 - co[0] - co[2]*c - co[3]) / co[1]
    print('%d: Brent needed for consensus $%.2f EPS with crack $%.2f -> $%.1f' % (yr, cons, c, b))
