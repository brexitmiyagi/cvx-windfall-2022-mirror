# The out-of-sample test again, on a wider sample.
# Adds the calm quarters (Q1-Q3 of 2023 and 2024) for every company I can source, and Eni, then fits each
# line's Dated weight on 2021-22 only and forecasts every later quarter blind:
#   forecast(t) = front month(t) + [realised(t-1) - front month(t-1)] + w x [gap(t) - gap(t-1)]
# t-1 is the previous reported quarter (Q4 isn't in the quarterly filings, so Q3 -> Q1 steps skip a quarter).
# Benchmarks: w = 0 (moves with the future) and w = 1 (moves with spot).
# Formal test: Diebold-Mariano on squared errors. Lines from the same company share dates, so for a company
# I average the loss difference across its lines on each date first, then test the mean (t, n-1 df).
# Woodside isn't here: its filings only round the oil price to whole dollars and it wasn't SEC-registered in 2021-22.
import os, numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
spot = eia.groupby(eia.index.strftime('%Y-%m')).mean()
fut = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_monthly.csv')).set_index('month').co1_avg
qm = lambda s, q: float(s[[f'{q[:4]}-{m:02d}' for m in range(3 * int(q[-1]) - 2, 3 * int(q[-1]) + 1)]].mean())
files = ['peer_realised_liquids_quarterly.csv', 'peer_realised_liquids_quarterly_2021_2022.csv',
         'peer_realised_liquids_quarterly_2023_2024.csv', 'eni_realised_liquids_quarterly.csv']
p = pd.concat([pd.read_csv(os.path.join(D, f)) for f in files], ignore_index=True)
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv'))
c = pd.DataFrame({'company': 'Chevron', 'series': 'international liquids', 'quarter': v.quarter, 'realised_usd_bbl': v.intl_liq_real})
p = pd.concat([p[['company', 'series', 'quarter', 'realised_usd_bbl']], c], ignore_index=True)
p = p[p.quarter.str[-1].isin(['1', '2', '3'])].drop_duplicates(['company', 'series', 'quarter'], keep='first')
p = p[p.company != 'Equinor']    # 2025-26 only
p['spot'] = [qm(spot, q) for q in p.quarter]; p['fut'] = [qm(fut, q) for q in p.quarter]
p['y'] = p.realised_usd_bbl - p.fut; p['gap'] = p.spot - p.fut

def weight(g, chevron):
    cols = [np.ones(len(g))]
    if chevron and (g.quarter >= '2025Q3').any() and (g.quarter < '2025Q3').any():
        cols.append((g.quarter >= '2025Q3').astype(float).values)
    X = np.column_stack(cols + [g.gap.values]); b, *_ = np.linalg.lstsq(X, g.y.values, rcond=None)
    return b[-1]

def run(fit_mask, test_mask, label):
    rows = []
    for (co, se), g in p.groupby(['company', 'series'], sort=False):
        g = g.sort_values('quarter').reset_index(drop=True)
        f, t = g[fit_mask(g)], g[test_mask(g)].reset_index(drop=True)
        if len(f) < 4 or len(t) < 3: continue
        w = weight(f, co == 'Chevron')
        for i in range(1, len(t)):
            q0, q1 = t.quarter[i - 1], t.quarter[i]
            if co == 'Chevron' and q0 < '2025Q3' <= q1: continue      # Hess joined
            base = t.fut[i] + t.y[i - 1]; dg = t.gap[i] - t.gap[i - 1]; a = t.realised_usd_bbl[i]
            rows.append(dict(company=co, series=se, step=f'{q0}->{q1}', date=q1, w=w, dgap=dg,
                             e_fit=a - base - w * dg, e0=a - base, e1=a - base - dg))
    r = pd.DataFrame(rows); rms = lambda s: float(np.sqrt((s ** 2).mean()))
    print(f'\n{label}')
    print('  %-15s %-32s %6s %5s %7s %7s %7s' % ('company', 'series', 'w_fit', 'steps', 'fitted', 'w=0', 'w=1'))
    for (co, se), g in r.groupby(['company', 'series'], sort=False):
        print('  %-15s %-32s %6.2f %5d %7.2f %7.2f %7.2f' % (co, se, g.w.iloc[0], len(g), rms(g.e_fit), rms(g.e0), rms(g.e1)))
    print('  Diebold-Mariano, squared error, fitted vs each benchmark (loss differences averaged across a company\'s lines per date):')
    for co, g in r.groupby('company', sort=False):
        for bench, col in (('w=0', 'e0'), ('w=1', 'e1')):
            d = (g[col] ** 2 - g.e_fit ** 2).groupby(g.date).mean()
            tt = d.mean() / (d.std(ddof=1) / np.sqrt(len(d))); pv = 2 * stats.t.sf(abs(tt), len(d) - 1)
            better = int((d > 0).sum())
            print('    %-15s vs %s: mean gain %+.2f $^2, t %.2f, p %.3f, fitted better on %d of %d dates' % (co, bench, d.mean(), tt, pv, better, len(d)))
    big = r[r.dgap.abs() >= 2]
    print('  Steps where the gap moved $2+ (%d): fitted %.2f | w=0 %.2f | w=1 %.2f' % (len(big), rms(big.e_fit), rms(big.e0), rms(big.e1)))
    return r

r1 = run(lambda g: g.quarter < '2023', lambda g: g.quarter >= '2023', 'FIT ON 2021-22, FORECAST 2023Q1-2026Q3 BLIND (calm years included)')
r2 = run(lambda g: g.quarter >= '2023', lambda g: g.quarter < '2023', 'REVERSE: FIT ON 2023-26, FORECAST 2021-22')
sq = r1[r1.dgap.abs() >= 2]
r1.round(3).to_csv(os.path.join(HERE, '..', 'results', 'out_of_sample_widened.csv'), index=False)

# Pooled across every line: does any weight learned from the other squeeze beat "moves with the future"?
print('\nPOOLED ACROSS ALL LINES (loss differences averaged across lines per date)')
for r, label in ((r1, 'fit 2021-22 -> 2023-26'), (r2, 'fit 2023-26 -> 2021-22')):
    for sub, nm in ((r, 'all steps'), (r[r.dgap.abs() >= 2], 'gap moved $2+')):
        for bench, col in (('w=0', 'e0'), ('w=1', 'e1')):
            d = (sub[col] ** 2 - sub.e_fit ** 2).groupby(sub.date).mean()
            if len(d) < 3: continue
            tt = d.mean() / (d.std(ddof=1) / np.sqrt(len(d))); pv = 2 * stats.t.sf(abs(tt), len(d) - 1)
            print('  %-24s %-14s vs %s: %d dates, mean gain %+.2f $^2, t %.2f, p %.3f, better on %d' % (label, nm, bench, len(d), d.mean(), tt, pv, int((d > 0).sum())))
