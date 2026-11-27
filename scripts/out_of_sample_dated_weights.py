# Out-of-sample test of the Dated weight.
# Fit each producer line's weight on one squeeze only, then forecast the other squeeze's quarterly
# realisations blind. To keep the forecast honest the level has to come from somewhere the fit never saw,
# so I forecast the way you would in real time: last reported quarter's discount to the front month,
# plus weight x the change in the spot-minus-future gap.
#   forecast realised(t) = front month(t) + [realised(t-1) - front month(t-1)] + w x [gap(t) - gap(t-1)]
# Compared against two rules that need no fitting: w = 0 (barrels move with the future) and w = 1 (with spot).
# Chevron's 2025Q2 -> 2025Q3 step is dropped because Hess's barrels joined that quarter.
# Equinor only has 2025-26, so it can't be tested this way.
import os, numpy as np, pandas as pd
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
p = pd.concat([a, b, c], ignore_index=True)[['company', 'series', 'quarter', 'realised_usd_bbl']].drop_duplicates(['company', 'series', 'quarter'])
p['spot'] = [qm(spot, q) for q in p.quarter]; p['fut'] = [qm(fut, q) for q in p.quarter]
p['y'] = p.realised_usd_bbl - p.fut; p['gap'] = p.spot - p.fut; p['ep'] = np.where(p.quarter < '2024', 'e22', 'e26')

def weight(g, chevron):
    # same spec as dated_weights.py, one episode: intercept (+ Hess step for Chevron) + w x gap
    cols = [np.ones(len(g))]
    if chevron and (g.quarter >= '2025Q3').any() and (g.quarter < '2025Q3').any():
        cols.append((g.quarter >= '2025Q3').astype(float).values)
    X = np.column_stack(cols + [g.gap.values]); bta, *_ = np.linalg.lstsq(X, g.y.values, rcond=None)
    return bta[-1]

rows = []
for (co, se), g in p.groupby(['company', 'series'], sort=False):
    g = g.sort_values('quarter')
    if set(g.ep) != {'e22', 'e26'}: continue
    for fit_ep, test_ep in (('e22', 'e26'), ('e26', 'e22')):
        w = weight(g[g.ep == fit_ep], co == 'Chevron'); t = g[g.ep == test_ep].reset_index(drop=True)
        for i in range(1, len(t)):
            q0, q1 = t.quarter[i - 1], t.quarter[i]
            if co == 'Chevron' and q0 == '2025Q2' and q1 == '2025Q3': continue
            base = t.fut[i] + t.y[i - 1]; dgap = t.gap[i] - t.gap[i - 1]
            rows.append(dict(company=co, series=se, fit_on=fit_ep, step=f'{q0}->{q1}', w_fit=w, dgap=dgap,
                             actual=t.realised_usd_bbl[i], err_fit=t.realised_usd_bbl[i] - (base + w * dgap),
                             err_w0=t.realised_usd_bbl[i] - base, err_w1=t.realised_usd_bbl[i] - (base + dgap)))
r = pd.DataFrame(rows)
rms = lambda s: float(np.sqrt((s ** 2).mean()))
for fit_ep, label in (('e22', 'FIT ON 2021-22, FORECAST 2025-26 BLIND'), ('e26', 'REVERSE: FIT ON 2025-26, FORECAST 2021-22')):
    s = r[r.fit_on == fit_ep]
    print(f'\n{label}  (RMS error, $/bbl; win = fitted weight beats BOTH no-fit rules on that step)')
    print('  %-15s %-34s %6s %5s %7s %7s %7s %6s' % ('company', 'series', 'w_fit', 'steps', 'fitted', 'w=0', 'w=1', 'wins'))
    for (co, se), g in s.groupby(['company', 'series'], sort=False):
        wins = int(((g.err_fit.abs() < g.err_w0.abs()) & (g.err_fit.abs() < g.err_w1.abs())).sum())
        b0 = int((g.err_fit.abs() < g.err_w0.abs()).sum())
        print('  %-15s %-34s %6.2f %5d %7.2f %7.2f %7.2f %3d/%d   beats w=0 %d/%d' % (co, se, g.w_fit.iloc[0], len(g), rms(g.err_fit), rms(g.err_w0), rms(g.err_w1), wins, len(g), b0, len(g)))
    big = s[s.dgap.abs() >= 2]
    print('  ALL LINES: fitted %.2f | w=0 %.2f | w=1 %.2f over %d steps; steps where the gap moved $2+: fitted %.2f | w=0 %.2f | w=1 %.2f (%d steps)'
          % (rms(s.err_fit), rms(s.err_w0), rms(s.err_w1), len(s), rms(big.err_fit), rms(big.err_w0), rms(big.err_w1), len(big)))
    cop = s[s.company == 'ConocoPhillips']; oth = s[s.company != 'ConocoPhillips']
    print('  ConocoPhillips lines: fitted %.2f | w=0 %.2f | w=1 %.2f (%d steps)   other lines: fitted %.2f | w=0 %.2f | w=1 %.2f (%d steps)'
          % (rms(cop.err_fit), rms(cop.err_w0), rms(cop.err_w1), len(cop), rms(oth.err_fit), rms(oth.err_w0), rms(oth.err_w1), len(oth)))
os.makedirs(os.path.join(HERE, '..', 'results'), exist_ok=True)
r.round(3).to_csv(os.path.join(HERE, '..', 'results', 'out_of_sample_dated_weights.csv'), index=False)
