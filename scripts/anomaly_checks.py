# Three anomalies in the realisation test, chased before publishing.
#  1) Chevron's international liquids "captured" more than 100% of the Dated premium. Is it barrel mix
#     (Partitioned Zone heavy barrels curtailed)? Check volumes quarter by quarter and size the bound.
#  2) Chevron's US liquids discount to WTI widened in 2026. Do NGL prices (Mont Belvieu propane) explain it?
#  3) ConocoPhillips' Alaska crude sold above Dated. Is it the Alaska North Slope marker?
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); D = os.path.join(HERE, '..', 'data')
from brent_futures_quarterly import quarter as fut_q
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv'))
s = pd.read_csv(os.path.join(D, 'chevron_quarterly_segments.csv'))[['q', 'brent']].rename(columns={'q': 'quarter'})
d = v.merge(s, on='quarter'); d['fut'] = [fut_q(q) for q in d.quarter]
d['vs_fut'] = d.intl_liq_real - d.fut; d['gap'] = d.brent - d.fut
base_f = d[d.quarter < '2026'].vs_fut.mean(); base_g = d[d.quarter < '2026'].gap.mean()
print('1) CHEVRON MIX CHECK. Pre-war (2023-2025) discount to the future %.2f, spot-future gap %.2f' % (base_f, base_g))
for r in d[d.quarter >= '2025Q3'].itertuples():
    print('  %s: international liquids %4.0f kb/d, discount to future %+.2f (vs pre-war %+.2f), spot-future gap %+.2f, excess over full capture %+.2f'
          % (r.quarter, r.intl_liq_kbd, r.vs_fut, r.vs_fut - base_f, r.gap, (r.vs_fut - base_f) - (r.gap - base_g)))
PZ, INTL25 = 65, float(d[d.quarter == '2025Q3'].intl_liq_kbd.iloc[0])
w = d[d.quarter >= '2026']; excess = ((w.vs_fut - base_f) - (w.gap - base_g)).mean()
sh = PZ / INTL25
print('  Partitioned Zone crude 65 kb/d in 2025 (10-K) = %.1f%% of international liquids. Even fully shut in, those barrels would have to sell $%.2f below Chevron\'s international average to explain the 2026 average excess of $%.2f'
      % (100 * sh, excess * (1 - sh) / sh, excess))
print('  and Q2 2026 volume (%.0f kb/d) was back at the Q3 2025 level (%.0f) while the excess was largest, so volume loss is not the driver'
      % (float(d[d.quarter == '2026Q2'].intl_liq_kbd.iloc[0]), INTL25))

q3 = d[d.quarter == '2025Q3'].iloc[0]; w26 = d[d.quarter >= '2026']
cap = ((w26.vs_fut * w26.intl_liq_kbd).sum() / w26.intl_liq_kbd.sum() - q3.vs_fut) / (w26.gap.mean() - q3.gap)
print('  the step came in 2025Q3, when Hess (Guyana) barrels joined: discount to the future %+.2f vs the 2023-2025Q2 average %+.2f.'
      % (q3.vs_fut, d[d.quarter < '2025Q3'].vs_fut.mean()))
print('  measured from the post-Hess quarter (2025Q3) instead, Chevron captured %.0f%% of the 2026 premium' % (100 * cap))

print('\n2) CHEVRON US LIQUIDS vs WTI AND PROPANE')
w = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_nyh.csv'), parse_dates=['date']).dropna(subset=['DCOILWTICO'])
wq = w.groupby(w.date.dt.to_period('Q')).DCOILWTICO.mean(); wq.index = wq.index.astype(str)
pr = pd.read_csv(os.path.join(D, 'eia_propane_mont_belvieu_monthly.csv')).set_index('month').propane_usd_gal
pq = lambda q: pr[[f'{q[:4]}-{m:02d}' for m in range(3 * int(q[-1]) - 2, 3 * int(q[-1]) + 1)]].mean() * 42
d['wti'] = [wq[q] for q in d.quarter]; d['propane_bbl'] = [pq(q) for q in d.quarter]
d['prop_ratio'] = d.propane_bbl / d.wti
X = np.column_stack([np.ones(len(d)), d.wti, d.propane_bbl]); co, *_ = np.linalg.lstsq(X, d.us_liq_real, rcond=None)
e = d.us_liq_real - X @ co; X1 = np.column_stack([np.ones(len(d)), d.wti]); c1, *_ = np.linalg.lstsq(X1, d.us_liq_real, rcond=None); e1 = d.us_liq_real - X1 @ c1
r2 = lambda e: 1 - (e ** 2).sum() / ((d.us_liq_real - d.us_liq_real.mean()) ** 2).sum()
for r in d.itertuples():
    print('  %s: US liquids %.2f, WTI %.2f, propane $%.2f/bbl (%.0f%% of WTI), discount to WTI %+.2f' % (r.quarter, r.us_liq_real, r.wti, r.propane_bbl, 100 * r.prop_ratio, r.us_liq_real - r.wti))
print('  fit on WTI alone: r2 %.2f; on WTI and propane: realised = %.2f + %.3f x WTI + %.3f x propane ($/bbl), r2 %.2f'
      % (r2(e1), *co, r2(e)))
pre, war = d[d.quarter < '2026'], d[d.quarter >= '2026']
print('  propane as a share of WTI: 2023-2025 %.0f%%, 2026 %.0f%%; 2026 miss of the WTI-only fit %+.2f, of the WTI+propane fit %+.2f'
      % (100 * pre.prop_ratio.mean(), 100 * war.prop_ratio.mean(), e1[d.quarter >= '2026'].mean(), e[d.quarter >= '2026'].mean()))

print('\n3) CONOCOPHILLIPS ALASKA vs THE ALASKA NORTH SLOPE MARKER (BP 6-K)')
a = pd.read_csv(os.path.join(D, 'bp_marker_prices_ans_brent.csv'))
c = pd.read_csv(os.path.join(D, 'peer_realised_liquids_quarterly.csv'))
c = c[(c.company == 'ConocoPhillips') & (c.series == 'Alaska crude')][['quarter', 'realised_usd_bbl']]
a = a.merge(c, on='quarter')
for r in a.itertuples():
    print('  %s: ANS %.2f, Brent %.2f (ANS minus Brent %+.2f); COP Alaska %.2f (minus ANS %+.2f)' % (r.quarter, r.ans_bp, r.brent_bp, r.ans_bp - r.brent_bp, r.realised_usd_bbl, r.realised_usd_bbl - r.ans_bp))
