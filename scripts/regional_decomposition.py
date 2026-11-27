# Chevron's own regional crude prices (10-K Table IV), measured against EIA's Brent spot (the Dated proxy),
# and a shift-share split of the change in the international average into "prices within each region" and
# "mix between regions". Annual only: Chevron doesn't report regional prices in its 10-Qs, so 2026 by region
# arrives with the 2026 10-K in February 2027. Volumes are net production (Table IV prices are per barrel sold).
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
x = pd.read_csv(os.path.join(D, 'chevron_10k_regional_crude_prices_volumes.csv'))
brent = pd.read_csv(os.path.join(D, 'eia_brent_annual.csv'), header=None, names=['year', 'brent'], skiprows=1).set_index('year').brent
x['disc'] = x.crude_price_usd_bbl - x.year.map(brent)
w = x.pivot(index='region', columns='year', values='net_crude_production_kbd'); d = x.pivot(index='region', columns='year', values='disc')
share = w / w.sum()
print('Discount to EIA Brent spot by region, $/bbl (volume share in brackets):')
for r in d.index: print('  %-18s ' % r + '  '.join('%d %+6.2f (%2.0f%%)' % (y, d.loc[r, y], 100 * share.loc[r, y]) for y in d.columns))
avg = (share * d).sum()
print('  International crude, volume-weighted: ' + ', '.join('%d %+.2f' % (y, avg[y]) for y in avg.index))
base_s = (share[2023] + share[2024]) / 2; base_d = (d[2023] + d[2024]) / 2
mix = ((share[2025] - base_s) * base_d).sum(); within = (base_s * (d[2025] - base_d)).sum(); inter = ((share[2025] - base_s) * (d[2025] - base_d)).sum()
print('\nChange, 2023-24 average to 2025: %+.2f = mix %+.2f + prices within regions %+.2f + interaction %+.2f' % (avg[2025] - (avg[2023] + avg[2024]) / 2, mix, within, inter))
for r in d.index:
    print('  %-18s mix %+.2f  within %+.2f' % (r, (share.loc[r, 2025] - base_s[r]) * base_d[r], base_s[r] * (d.loc[r, 2025] - base_d[r])))
# Guyana full-year: 119 kbd averaged over 2025 for 167 days owned -> ~260 kbd run-rate. Pro-forma 2025 with Guyana
# at run-rate inside Other Americas, at Other Americas' 2025 discount (Chevron's own number, not Hess's).
g = 119 * 365 / 167 - 119
w2 = w[2025].astype(float).copy(); w2['Other Americas'] += g; s2 = w2 / w2.sum()
print('\nPro-forma 2025, Guyana at its ~%.0f kbd run-rate: international crude %+.2f (vs %+.2f reported mix)' % (119 * 365 / 167, (s2 * d[2025]).sum(), avg[2025]))
print('TCO volume share 2023-24 %.0f%% -> 2025 %.0f%%; its discount ~%+.0f, so the expansion pulls the average DOWN.' % (100 * base_s['TCO (affiliates)'], 100 * share.loc['TCO (affiliates)', 2025], d.loc['TCO (affiliates)', 2025]))

# Quarterly: Chevron's international crude (10-Q, liftings basis, includes affiliates) against EIA Brent spot and
# against the ICE front month, 2023-2026. This is where 2026 shows up, without the regional split.
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
spot = eia.groupby(eia.index.strftime('%Y-%m')).mean()
fut = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_monthly.csv')).set_index('month').co1_avg
qm = lambda s, q: float(s[[f'{q[:4]}-{m:02d}' for m in range(3 * int(q[-1]) - 2, 3 * int(q[-1]) + 1)]].mean())
q = pd.read_csv(os.path.join(D, 'chevron_intl_crude_quarterly.csv'))
q['vs_dated'] = [r.intl_crude_usd_bbl - qm(spot, r.quarter) for r in q.itertuples()]
q['vs_fut'] = [r.intl_crude_usd_bbl - qm(fut, r.quarter) for r in q.itertuples()]
print('\nChevron international crude, quarterly, $/bbl:')
for r in q.itertuples(): print('  %s  %.2f  vs EIA Brent spot %+.2f  vs front month %+.2f' % (r.quarter, r.intl_crude_usd_bbl, r.vs_dated, r.vs_fut))
pre = q[q.quarter < '2025Q3']; post = q[q.quarter >= '2026']
print('  Averages vs EIA Brent spot: 2023Q1-2025Q2 %+.2f, 2026Q1-Q3 %+.2f (change %+.2f)' % (pre.vs_dated.mean(), post.vs_dated.mean(), post.vs_dated.mean() - pre.vs_dated.mean()))
print('  Averages vs front month:    2023Q1-2025Q2 %+.2f, 2026Q1-Q3 %+.2f (change %+.2f)' % (pre.vs_fut.mean(), post.vs_fut.mean(), post.vs_fut.mean() - pre.vs_fut.mean()))
