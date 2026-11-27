# Which Brent should the cash model be fitted on, EIA spot (Dated) or the ICE front-month future?
# In 2026 spot ran far above the future (spot_vs_futures.py), so the choice matters.
# Test: Chevron's international liquids realisation (10-Q) minus each price, by quarter. The better
# regressor is the one Chevron's realisation keeps a steady discount to. Then fit on both and show
# what each does to fair value, the target and the rating.
import os, sys, io, contextlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
D = os.path.join(HERE, '..', 'data')
with contextlib.redirect_stdout(io.StringIO()):
    import fair_value_target_scenarios as m
    import rating_and_target as rt
from brent_futures_quarterly import quarter as fut_q
seg = pd.read_csv(os.path.join(D, 'chevron_quarterly_segments.csv')).dropna(subset=['cffo_xwc']).copy()
seg['fut'] = [fut_q(x) for x in seg.q]
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv')).rename(columns={'quarter': 'q'})
c = seg.merge(v[['q', 'intl_liq_real']], on='q')
c['vs_spot'] = c.intl_liq_real - c.brent; c['vs_fut'] = c.intl_liq_real - c.fut
print('international liquids realisation minus each price ($/bbl):')
for _, r in c.iterrows():
    print('  %s: realised %.2f, spot %.2f, future %.2f -> vs spot %+.2f, vs future %+.2f' % (r.q, r.intl_liq_real, r.brent, r.fut, r.vs_spot, r.vs_fut))
pre, war = c[c.q < '2026'], c[c.q >= '2026']
print('2023-2025: vs spot mean %+.2f (sd %.2f), vs future mean %+.2f (sd %.2f)' % (pre.vs_spot.mean(), pre.vs_spot.std(), pre.vs_fut.mean(), pre.vs_fut.std()))
print('2026:      vs spot mean %+.2f, vs future mean %+.2f' % (war.vs_spot.mean(), war.vs_fut.mean()))
print('all quarters: sd vs spot %.2f, sd vs future %.2f' % (c.vs_spot.std(), c.vs_fut.std()))
print('2026 change in the discount: to spot %+.2f, to the future %+.2f; average 2026 spot-future gap %+.2f'
      % (war.vs_spot.mean() - pre.vs_spot.mean(), war.vs_fut.mean() - pre.vs_fut.mean(), (war.brent - war.fut).mean()))
seg['hess'] = (seg.q >= '2025Q3').astype(int)
PX27, DIV = 213.60, 7.12
band = lambda ret, r: 'SELL' if ret < 100 * r - 5 else ('BUY' if ret > 100 * r + 5 else 'HOLD')
for lab, col in [('EIA spot (base)', 'brent'), ('front-month future', 'fut')]:
    X = np.column_stack([np.ones(len(seg)), seg[col], seg.ny211, seg.hess])
    co, *_ = np.linalg.lstsq(X, seg.cffo_xwc, rcond=None)
    res = seg.cffo_xwc - X @ co; r2 = 1 - (res ** 2).sum() / ((seg.cffo_xwc - seg.cffo_xwc.mean()) ** 2).sum()
    m.co[:] = co
    fv = m.dcf(m.STRIP, m.CRACK, r=0.07); t = rt.target(0.07)
    ret25, ret27 = 100 * ((t + DIV) / 210.95 - 1), 100 * ((t + DIV) / PX27 - 1)
    print('fit on %-19s Brent slope %.3f, crack %.3f, r2 %.2f -> fair value $%.2f, target $%.2f, return %+.1f%% (25 Nov) / %+.1f%% (27 Nov close $%.2f): %s'
          % (lab, co[1], co[2], r2, fv, t, ret25, ret27, PX27, band(ret27, 0.07)))
