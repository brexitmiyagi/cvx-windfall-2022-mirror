# Who got paid 2026's physical premium, quarter by quarter.
# For each company and region: realised price minus four benchmarks, by quarter, Q1-Q3 2025 (pre-war)
# and Q1-Q3 2026: Dated spot, Dated spot lagged one month, the ICE front-month future, and the future
# lagged one month. The benchmark whose discount stays steadiest across the six quarters is the one the
# barrels behave like. Then a pre-registered Q4 2026 realisation for each, scored when they report.
# Volume-weighted where the filing gives volumes (Chevron, ConocoPhillips); simple averages otherwise.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
spot = eia.groupby(eia.index.strftime('%Y-%m')).mean()
fut = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_monthly.csv')).set_index('month').co1_avg
def qavg(s, q, lag=0):
    y, n = int(q[:4]), int(q[-1]); end = pd.Period(f'{y}-{3 * n:02d}', 'M') - lag
    return float(s[[str(end - k) for k in range(3)]].mean())
BM = {'spot': (spot, 0), 'spot lagged 1m': (spot, 1), 'future': (fut, 0), 'future lagged 1m': (fut, 1)}
import sys as _s
EPISODE = _s.argv[1] if len(_s.argv) > 1 else '2026'
if EPISODE == '2022':
    p = pd.read_csv(os.path.join(D, 'peer_realised_liquids_quarterly_2021_2022.csv'))
    qs = ['2021Q1', '2021Q2', '2021Q3', '2022Q1', '2022Q2', '2022Q3']
else:
    p = pd.read_csv(os.path.join(D, 'peer_realised_liquids_quarterly.csv'))
    v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv'))
    qs = ['2025Q1', '2025Q2', '2025Q3', '2026Q1', '2026Q2', '2026Q3']
    cv = v[v.quarter.isin(qs)]
    p = pd.concat([p, pd.DataFrame({'company': 'Chevron', 'series': 'international liquids', 'what_it_includes': 'crude, condensate and NGLs',
                                    'quarter': cv.quarter, 'realised_usd_bbl': cv.intl_liq_real, 'volume_kbd': cv.intl_liq_kbd, 'source': 'Chevron 10-Qs'})])
PRE_YEAR = qs[0][:4]
p['volume_kbd'] = pd.to_numeric(p.volume_kbd, errors='coerce').fillna(1.0)
for k, (s, lag) in BM.items():
    p['d_' + k] = p.realised_usd_bbl - [qavg(s, q, lag) for q in p.quarter]
wavg = lambda g, c: float((g[c] * g.volume_kbd).sum() / g.volume_kbd.sum())
gap25 = np.mean([qavg(spot, q) - qavg(fut, q) for q in qs[:3]]); gap26 = np.mean([qavg(spot, q) - qavg(fut, q) for q in qs[3:]])
print('episode %s; spot minus future, quarterly average: pre %+.2f, shock %+.2f' % (EPISODE, gap25, gap26))
out = []
for (c, s), g in p.groupby(['company', 'series'], sort=False):
    pre, war = g[g.quarter.str[:4] == PRE_YEAR], g[g.quarter.str[:4] != PRE_YEAR]
    sds = {k: float(g['d_' + k].std()) for k in BM}
    best = min(sds, key=sds.get)
    chg_f = wavg(war, 'd_future') - wavg(pre, 'd_future')
    cap = 100 * chg_f / (gap26 - gap25)
    out.append(dict(company=c, series=s, includes=g.what_it_includes.iloc[0], steadiest=best,
                    sd_spot=sds['spot'], sd_spot_lag=sds['spot lagged 1m'], sd_fut=sds['future'], sd_fut_lag=sds['future lagged 1m'],
                    disc_spot_2025=wavg(pre, 'd_spot'), disc_spot_2026=wavg(war, 'd_spot'),
                    disc_fut_2025=wavg(pre, 'd_future'), disc_fut_2026=wavg(war, 'd_future'), captured_pct=cap,
                    disc_best_2026=wavg(war, 'd_' + best), sd_best=sds[best]))
t = pd.DataFrame(out)
pd.set_option('display.width', 250)
print(t[['company', 'series', 'steadiest', 'sd_spot', 'sd_spot_lag', 'sd_fut', 'sd_fut_lag', 'disc_spot_2025', 'disc_spot_2026', 'disc_fut_2025', 'disc_fut_2026', 'captured_pct']].round(2).to_string(index=False))
if EPISODE == '2026':
    # Q4 2026 benchmarks: October actuals, then CME's November and December swaps (forward_physical_premium.py)
    sw = pd.read_csv(os.path.join(D, 'cme_dated_vs_front_month_swaps.csv')); sw = sw[sw.trade_date == sw.trade_date.max()].set_index('contract_month')
    dn, dd = sw.loc['NOV 26', 'dated_brent_platts_swap'], sw.loc['DEC 26', 'dated_brent_platts_swap']
    fn, fd = sw.loc['NOV 26', 'brent_ice_calendar_swap'], sw.loc['DEC 26', 'brent_ice_calendar_swap']
    q4_spot = (spot['2026-10'] + dn + dd) / 3; q4_fut = (fut['2026-10'] + fn + fd) / 3
    q4_spot_lag = (spot['2026-09'] + spot['2026-10'] + dn) / 3; q4_fut_lag = (fut['2026-09'] + fut['2026-10'] + fn) / 3
    Q4 = {'spot': q4_spot, 'spot lagged 1m': q4_spot_lag, 'future': q4_fut, 'future lagged 1m': q4_fut_lag}
    print('\nQ4 2026 benchmarks: spot %.2f, spot lagged 1m %.2f, future %.2f, future lagged 1m %.2f' % (q4_spot, q4_spot_lag, q4_fut, q4_fut_lag))
    print('PRE-REGISTERED Q4 2026 REALISATIONS (steadiest benchmark + its 2026 average discount, range +/- 1 sd of that discount):')
    for r in t.itertuples():
        c = Q4[r.steadiest] + r.disc_best_2026
        print('  %-15s %-32s %-16s $%.2f (range $%.2f to $%.2f)' % (r.company, r.series, r.steadiest, c, c - r.sd_best, c + r.sd_best))
t.round(2).to_csv(os.path.join(HERE, '..', 'results', 'peer_realisations_quarterly_%s.csv' % EPISODE), index=False)
