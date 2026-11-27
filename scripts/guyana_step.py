# Why Chevron's international oil price moved in a step in 2025Q3 and not with spot.
# Hypothesis: Guyana's crude sells close to Brent, so adding Hess's Guyana barrels raised the level of
# Chevron's average realisation without much changing its sensitivity to the spot-minus-future gap.
# Data: Hess 10-Q "Average Selling Prices", Guyana crude per barrel excluding hedging (Hess stopped hedging
# in 2024, so the two lines are equal from then); Q4 isn't in the 10-Qs. Chevron's 2025 10-K for Guyana volume.
import os, numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
spot = eia.groupby(eia.index.strftime('%Y-%m')).mean()
fut = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_monthly.csv')).set_index('month').co1_avg
qm = lambda s, q: float(s[[f'{q[:4]}-{m:02d}' for m in range(3 * int(q[-1]) - 2, 3 * int(q[-1]) + 1)]].mean())
g = pd.read_csv(os.path.join(D, 'hess_guyana_realised_crude.csv'))
g['spot'] = [qm(spot, q) for q in g.quarter]; g['fut'] = [qm(fut, q) for q in g.quarter]
g['vs_fut'] = g.guyana_crude_usd_bbl_ex_hedging - g.fut; g['vs_spot'] = g.guyana_crude_usd_bbl_ex_hedging - g.spot; g['gap'] = g.spot - g.fut
print('Hess Guyana crude vs Brent, $/bbl')
print(g[['quarter', 'guyana_crude_usd_bbl_ex_hedging', 'hess_guyana_net_crude_kbd', 'fut', 'spot', 'vs_fut', 'vs_spot', 'gap']].round(2).to_string(index=False))

def fit(d, cols):
    X = np.column_stack(cols + [d.gap.values]); b, *_ = np.linalg.lstsq(X, d.vs_fut.values, rcond=None)
    e = d.vs_fut.values - X @ b; df = len(d) - X.shape[1]; se = np.sqrt(e @ e / df * np.linalg.inv(X.T @ X)[-1, -1])
    return b[-1], stats.t.ppf(0.975, df) * se, df
w, h, df = fit(g, [np.ones(len(g))])
print('\nGuyana Dated weight, 2021Q1-2025Q1, one intercept: %.2f (+/-%.2f, df %d)' % (w, h, df))
e = np.where(g.quarter < '2023', 1.0, 0.0)
w2, h2, df2 = fit(g, [e, 1 - e])
print('Guyana Dated weight, separate intercepts for 2021-22 and 2023-25: %.2f (+/-%.2f, df %d)' % (w2, h2, df2))
calm = g[(g.quarter >= '2023') & (g.quarter <= '2025Q1')]
print('Guyana vs front month, 2023Q1-2025Q1 average: %+.2f (vs EIA spot %+.2f)' % (calm.vs_fut.mean(), calm.vs_spot.mean()))

# The mix arithmetic. Chevron's own international liquids before Hess, same quarters.
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv'))
v['fut'] = [qm(fut, q) for q in v.quarter]; v['vs_fut'] = v.intl_liq_real - v.fut
pre = v[(v.quarter >= '2023') & (v.quarter <= '2025Q2')]; post = v[v.quarter >= '2026']
# Chevron's 2025 10-K: Guyana net crude 119 kbd averaged over all of 2025, owned from 18 July (167 days incl. the day)
guy_kbd = 119 * 365 / 167
share = guy_kbd / post.intl_liq_kbd.mean()
print('\nChevron international liquids vs front month: 2023Q1-2025Q2 average %+.2f, 2026Q1-Q3 average %+.2f, change %+.2f'
      % (pre.vs_fut.mean(), post.vs_fut.mean(), post.vs_fut.mean() - pre.vs_fut.mean()))
print('Guyana run-rate after the close: about %.0f kbd (10-K 119 kbd x 365/167), %.0f%% of 2026 international liquids (%.0f kbd)'
      % (guy_kbd, 100 * share, post.intl_liq_kbd.mean()))
step = share * (calm.vs_fut.mean() - pre.vs_fut.mean())
print('Level step from the mix alone, at calm-period discounts: %.0f%% x (%+.2f - %+.2f) = %+.2f a barrel' % (100 * share, calm.vs_fut.mean(), pre.vs_fut.mean(), step))
print('Sensitivity added by the mix: %.0f%% x Guyana weight %.2f = %+.2f to Chevron\'s Dated weight, against an interval of +/-0.63'
      % (100 * share, w, share * w))
