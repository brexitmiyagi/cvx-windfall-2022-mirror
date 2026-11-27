# One number per producer line: the "Dated weight".
#   realised - front month = a(episode) + w x (EIA Brent spot - front month) + e
# w = 1 means the barrels move with EIA's Brent spot (Dated-like), w = 0 with the ICE front month.
# Quarterly Q1-Q3 of 2021, 2022, 2025 and 2026, with a separate intercept for each episode
# (2021-22 and 2025-26) so a change in quality discount between episodes doesn't count; Chevron also
# gets a step at 2025Q3 when Hess's barrels joined. 95% intervals from t with the residual degrees
# of freedom. Pooled across both episodes, and each episode on its own.
import os, sys, numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
spot = eia.groupby(eia.index.strftime('%Y-%m')).mean()
fut = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_monthly.csv')).set_index('month').co1_avg
qm = lambda s, q: float(s[[f'{q[:4]}-{m:02d}' for m in range(3 * int(q[-1]) - 2, 3 * int(q[-1]) + 1)]].mean())
a = pd.read_csv(os.path.join(D, 'peer_realised_liquids_quarterly.csv'))
b = pd.read_csv(os.path.join(D, 'peer_realised_liquids_quarterly_2021_2022.csv'))
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv'))
cv = v[v.quarter.isin(['2025Q1', '2025Q2', '2025Q3', '2026Q1', '2026Q2', '2026Q3'])]
c = pd.DataFrame({'company': 'Chevron', 'series': 'international liquids', 'quarter': cv.quarter, 'realised_usd_bbl': cv.intl_liq_real})
p = pd.concat([a, b, c], ignore_index=True)[['company', 'series', 'quarter', 'realised_usd_bbl']]
p['spot'] = [qm(spot, q) for q in p.quarter]; p['fut'] = [qm(fut, q) for q in p.quarter]
p['y'] = p.realised_usd_bbl - p.fut; p['gap'] = p.spot - p.fut; p['ep'] = np.where(p.quarter < '2024', 'e22', 'e26')
def fit(g):
    cols = [np.ones(len(g)) * (g.ep == e) for e in sorted(g.ep.unique())]
    if g.company.iloc[0] == 'Chevron': cols.append(((g.quarter >= '2025Q3')).astype(float).values)
    X = np.column_stack(cols + [g.gap.values]); X = X[:, X.any(axis=0)]
    bta, *_ = np.linalg.lstsq(X, g.y.values, rcond=None); e = g.y.values - X @ bta; df = len(g) - X.shape[1]
    if df <= 0: return np.nan, np.nan, df
    se = np.sqrt((e @ e / df) * np.linalg.inv(X.T @ X)[-1, -1]); return bta[-1], stats.t.ppf(0.975, df) * se, df
rows = []
for (co, se_), g in p.groupby(['company', 'series'], sort=False):
    w, h, df = fit(g)
    out = {'company': co, 'series': se_, 'quarters': len(g), 'dated_weight': w, 'ci95': h, 'df': df}
    for ep in ('e22', 'e26'):
        gg = g[g.ep == ep]
        if len(gg) >= 4: out['w_' + ep], out['ci_' + ep], _ = fit(gg)
    rows.append(out)
t = pd.DataFrame(rows).sort_values('dated_weight', ascending=False)
print('Dated weight (1 = moves with EIA Brent spot, 0 = with the ICE front month), 95% interval:')
for r in t.itertuples():
    ep22 = '' if pd.isna(getattr(r, 'w_e22', np.nan)) else ' | 2021-22 alone %.2f (+/-%.2f)' % (r.w_e22, r.ci_e22)
    ep26 = '' if pd.isna(getattr(r, 'w_e26', np.nan)) else ' | 2025-26 alone %.2f (+/-%.2f)' % (r.w_e26, r.ci_e26)
    print('  %-15s %-32s %2d quarters: %.2f (+/-%.2f)%s%s' % (r.company, r.series, r.quarters, r.dated_weight, r.ci95, ep22, ep26))
t.round(3).to_csv(os.path.join(HERE, '..', 'results', 'dated_weights.csv'), index=False)

# Pre-registered Q4 2026 realisations from the same regression (2025-26 intercept, Chevron post-Hess),
# with 68% prediction intervals. Q4 benchmarks: October actuals plus CME's 25 November swaps
# (forward_physical_premium.py): EIA-basis spot $105.30, front month $97.68.
Q4_SPOT, Q4_FUT = 105.30, 97.68
print('\nPRE-REGISTERED Q4 2026 (front month $%.2f + intercept + weight x gap $%.2f), 68%% prediction interval:' % (Q4_FUT, Q4_SPOT - Q4_FUT))
for (co, se_), g in p.groupby(['company', 'series'], sort=False):
    cols = [np.ones(len(g)) * (g.ep == e) for e in sorted(g.ep.unique())]
    if co == 'Chevron': cols.append((g.quarter >= '2025Q3').astype(float).values)
    X = np.column_stack(cols + [g.gap.values]); keep = X.any(axis=0); X = X[:, keep]
    bta, *_ = np.linalg.lstsq(X, g.y.values, rcond=None); e = g.y.values - X @ bta; df = len(g) - X.shape[1]
    x0 = []
    for e_ in sorted(g.ep.unique()): x0.append(1.0 if e_ == 'e26' else 0.0)
    if co == 'Chevron': x0.append(1.0)
    x0 = np.array(x0 + [Q4_SPOT - Q4_FUT])[keep]
    s2 = e @ e / df; pse = np.sqrt(s2 * (1 + x0 @ np.linalg.inv(X.T @ X) @ x0)); h = stats.t.ppf(0.84, df) * pse
    f = Q4_FUT + x0 @ bta
    print('  %-15s %-32s $%.2f ($%.2f to $%.2f)' % (co, se_, f, f - h, f + h))


# Robustness: control for the oil price level. Spot-over-future gaps are widest when oil is highest,
# and discounts that are a percentage of price move with the level, so add the front month as a
# second regressor (and, as a second check, the dependent variable as a percentage of the front month).
print('\nROBUSTNESS: Dated weight controlling for the front-month level, and in percentage terms')
for (co, se_), g in p.groupby(['company', 'series'], sort=False):
    cols = [np.ones(len(g)) * (g.ep == e) for e in sorted(g.ep.unique())]
    if co == 'Chevron': cols.append((g.quarter >= '2025Q3').astype(float).values)
    X = np.column_stack(cols + [g.fut.values, g.gap.values]); X = X[:, X.any(axis=0)]
    bta, *_ = np.linalg.lstsq(X, g.y.values, rcond=None); e = g.y.values - X @ bta; df = len(g) - X.shape[1]
    se = np.sqrt((e @ e / df) * np.diag(np.linalg.inv(X.T @ X))); h = stats.t.ppf(0.975, df) * se
    # percentage version: (realised / front month - 1) on (gap / front month)
    yp = g.realised_usd_bbl.values / g.fut.values - 1; xp = g.gap.values / g.fut.values
    Xp = np.column_stack(cols + [xp]); Xp = Xp[:, Xp.any(axis=0)]
    bp, *_ = np.linalg.lstsq(Xp, yp, rcond=None); ep_ = yp - Xp @ bp; dfp = len(g) - Xp.shape[1]
    sep = np.sqrt((ep_ @ ep_ / dfp) * np.linalg.inv(Xp.T @ Xp)[-1, -1]); hp = stats.t.ppf(0.975, dfp) * sep
    print('  %-15s %-32s weight %.2f (+/-%.2f), level %+.3f per $1 (+/-%.3f), df %d | percentage version %.2f (+/-%.2f)'
          % (co, se_, bta[-1], h[-1], bta[-2], h[-2], df, bp[-1], hp))

# For a Chevron holder: Q1 2027 international liquids from the same fit, using CME's January-March
# swaps of 25 November (Dated and ICE calendar swap averages).
sw = pd.read_csv(os.path.join(D, 'cme_dated_vs_front_month_swaps.csv')); sw = sw[sw.trade_date == sw.trade_date.max()].set_index('contract_month')
q1d = sw.loc[['JAN 27', 'FEB 27', 'MAR 27'], 'dated_brent_platts_swap'].mean(); q1f = sw.loc[['JAN 27', 'FEB 27', 'MAR 27'], 'brent_ice_calendar_swap'].mean()
g = p[p.company == 'Chevron']
X = np.column_stack([np.ones(len(g)) * (g.ep == 'e22'), np.ones(len(g)) * (g.ep == 'e26'), (g.quarter >= '2025Q3').astype(float).values, g.gap.values])
X = X[:, X.any(axis=0)]; bta, *_ = np.linalg.lstsq(X, g.y.values, rcond=None)
x0 = np.array([0.0, 1.0, 1.0, q1d - q1f])[-X.shape[1]:] if X.shape[1] == 4 else np.array([1.0, 1.0, q1d - q1f])
print('\nChevron Q1 2027 international liquids: front month $%.2f, gap %+.2f -> $%.2f' % (q1f, q1d - q1f, q1f + x0 @ bta))
