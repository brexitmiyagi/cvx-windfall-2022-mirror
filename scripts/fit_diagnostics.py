# Four checks on the cash fit before I trust the rating:
#   1) where the gap between the spot and futures fair values comes from, coefficient by coefficient
#   2) out of sample: fit both on 2023-2025, predict 2026's cash, see which does better
#   3) a residual bootstrap of the spot fit: the range of fair value and target, and how often it's a SELL
#   4) the same realisation test on US liquids (against WTI spot and the WTI front-month future)
import os, sys, io, contextlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
D = os.path.join(HERE, '..', 'data')
with contextlib.redirect_stdout(io.StringIO()):
    import fair_value_target_scenarios as m
    import rating_and_target as rt
from brent_futures_quarterly import quarter as fut_q
seg = pd.read_csv(os.path.join(D, 'chevron_quarterly_segments.csv')).dropna(subset=['cffo_xwc']).copy()
seg['fut'] = [fut_q(x) for x in seg.q]; seg['hess'] = (seg.q >= '2025Q3').astype(int)
R, PX27, DIV = 0.07, 213.60, 7.12
def fit(df, col):
    X = np.column_stack([np.ones(len(df)), df[col], df.ny211, df.hess])
    co, *_ = np.linalg.lstsq(X, df.cffo_xwc, rcond=None); return co, X
def fv_with(co):
    m.co[:] = co; return m.dcf(m.STRIP, m.CRACK, r=R)
co_s, Xs = fit(seg, 'brent'); co_f, Xf = fit(seg, 'fut')
base_s, base_f = fv_with(co_s), fv_with(co_f)

print('1) FAIR VALUE GAP BY COEFFICIENT (fair value is linear in the coefficients, so this adds up exactly)')
names = ['constant', 'Brent slope', 'crack slope', 'post-Hess']
for k, n in enumerate(names):
    c = co_s.copy(); c[k] = co_f[k]
    print('  %-12s spot %+.4f, futures %+.4f -> %+.2f a share' % (n, co_s[k], co_f[k], fv_with(c) - base_s))
print('  total %+.2f (spot $%.2f, futures $%.2f)' % (base_f - base_s, base_s, base_f))
# what the futures fit says about cash at the strip vs the spot fit, at 2027 and 2030 prices
for y in (2027, 2030):
    q = lambda co: co[0] + co[1] * m.STRIP[y] + co[2] * m.CRACK[y] + co[3]
    print('  %d quarterly cash at the strip: spot fit $%.2fbn, futures fit $%.2fbn' % (y, q(co_s), q(co_f)))

print('\n2) OUT OF SAMPLE: fit on 2023Q1-2025Q4, predict 2026Q1-Q3 operating cash before working capital ($bn)')
tr, te = seg[seg.q < '2026'], seg[seg.q >= '2026']
for lab, col in [('EIA spot', 'brent'), ('front-month future', 'fut')]:
    co, _ = fit(tr, col)
    pred = co[0] + co[1] * te[col] + co[2] * te.ny211 + co[3] * te.hess
    err = te.cffo_xwc - pred
    print('  %-19s predicted %s vs actual %s; errors %s; root mean square %.2f, total miss %+.1f'
          % (lab, ', '.join('%.1f' % x for x in pred), ', '.join('%.1f' % x for x in te.cffo_xwc), ', '.join('%+.1f' % x for x in err), np.sqrt((err ** 2).mean()), err.sum()))

print('\n3) BOOTSTRAP OF THE SPOT FIT (residuals resampled 1,000 times, refitted, revalued at 7.0%)')
rng = np.random.default_rng(2026)
res = seg.cffo_xwc.values - Xs @ co_s
fvs, tgs = [], []
for _ in range(1000):
    y = Xs @ co_s + rng.choice(res, len(res), replace=True)
    co, *_ = np.linalg.lstsq(Xs, y, rcond=None)
    m.co[:] = co; fvs.append(m.dcf(m.STRIP, m.CRACK, r=R)); tgs.append(rt.target(R))
fvs, tgs = np.array(fvs), np.array(tgs)
ret = 100 * ((tgs + DIV) / PX27 - 1)
print('  fair value: median $%.2f, 90%% range $%.2f to $%.2f' % (np.median(fvs), *np.percentile(fvs, [5, 95])))
print('  12-month target: median $%.2f, 90%% range $%.2f to $%.2f' % (np.median(tgs), *np.percentile(tgs, [5, 95])))
print('  from the 27 Nov close $%.2f: SELL (return under 2%%) in %.0f%% of resamples, HOLD %.0f%%, BUY %.0f%%'
      % (PX27, 100 * (ret < 2).mean(), 100 * ((ret >= 2) & (ret <= 12)).mean(), 100 * (ret > 12).mean()))
m.co[:] = co_s

print('\n4) US LIQUIDS: realisation minus WTI spot and minus the WTI front-month future ($/bbl)')
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv')).rename(columns={'quarter': 'q'})
w = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_nyh.csv'), parse_dates=['date']).dropna(subset=['DCOILWTICO'])
wq = w.groupby(w.date.dt.to_period('Q')).DCOILWTICO.mean(); wq.index = wq.index.astype(str)
cl = pd.read_csv(os.path.join(D, 'sa_wti_front_month_futures_monthly.csv')).set_index('month').cl1_avg
clq = lambda q: cl[[f'{q[:4]}-{mm:02d}' for mm in range(3 * int(q[-1]) - 2, 3 * int(q[-1]) + 1)]].mean()
u = v[v.q.isin(seg.q)].copy()
u['wti'] = [wq[x] for x in u.q]; u['cl1'] = [clq(x) for x in u.q]
u['vs_spot'] = u.us_liq_real - u.wti; u['vs_fut'] = u.us_liq_real - u.cl1
for _, r in u.iterrows():
    print('  %s: realised %.2f, WTI spot %.2f, WTI future %.2f -> vs spot %+.2f, vs future %+.2f' % (r.q, r.us_liq_real, r.wti, r.cl1, r.vs_spot, r.vs_fut))
pre, war = u[u.q < '2026'], u[u.q >= '2026']
print('  2023-2025 mean: vs spot %+.2f (sd %.2f), vs future %+.2f (sd %.2f); 2026: vs spot %+.2f, vs future %+.2f; 2026 WTI spot-future gap %+.2f'
      % (pre.vs_spot.mean(), pre.vs_spot.std(), pre.vs_fut.mean(), pre.vs_fut.std(), war.vs_spot.mean(), war.vs_fut.mean(), (war.wti - war.cl1).mean()))
