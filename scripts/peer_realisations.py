# Did the other majors' international oil sell like spot or like the future in 2026?
# For each company: change in realised price from the pre-war period to 2026, against the change in
# EIA spot (Dated) Brent and in the ICE front-month future over the same months. A company whose
# oil sells off Dated should move with spot; one that sells off the future (or with a lag) with it.
# Pre-war period: 9M 2025 for those that report nine months, 4Q 2025 for Exxon (its supplement
# only goes back four quarters). Shell doesn't publish a realised liquids price, so it isn't here.
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'data')
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
spot = eia.groupby(eia.index.strftime('%Y-%m')).mean()
fut = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_monthly.csv')).set_index('month').co1_avg
months = {'9M2025': [f'2025-{i:02d}' for i in range(1, 10)], '9M2026': [f'2026-{i:02d}' for i in range(1, 10)],
          '4Q2025': ['2025-10', '2025-11', '2025-12'], '1Q2026': ['2026-01', '2026-02', '2026-03'],
          '2Q2026': ['2026-04', '2026-05', '2026-06'], '3Q2026': ['2026-07', '2026-08', '2026-09']}
bm = lambda s, p: s[months[p]].mean()
p = pd.read_csv(os.path.join(D, 'peer_realised_liquids_2025_2026.csv'))
# Chevron international liquids, volume-weighted over the same windows, from my 10-Q table
v = pd.read_csv(os.path.join(D, 'chevron_upstream_volumes_realizations.csv'))
def cvx(qs):
    s = v[v.quarter.isin(qs)]; return float((s.intl_liq_real * s.intl_liq_kbd).sum() / s.intl_liq_kbd.sum())
rows = [('Chevron', 'international liquids', '9M2025', cvx(['2025Q1', '2025Q2', '2025Q3'])),
        ('Chevron', 'international liquids', '9M2026', cvx(['2026Q1', '2026Q2', '2026Q3']))]
rows += [(r.company, r.series, r.period, r.realised_usd_bbl) for r in p.itertuples()]
df = pd.DataFrame(rows, columns=['company', 'series', 'period', 'real'])
xom = df[df.company == 'ExxonMobil']
df = df[df.company != 'ExxonMobil']
out = []
for (c, s), g in df.groupby(['company', 'series'], sort=False):
    a, b = g.set_index('period').real['9M2025'], g.set_index('period').real['9M2026']
    out.append((c, s, '9M25 to 9M26', a, b, bm(spot, '9M2025'), bm(spot, '9M2026'), bm(fut, '9M2025'), bm(fut, '9M2026')))
xa = float(xom[xom.period == '4Q2025'].real.iloc[0]); xb = float(xom[xom.period != '4Q2025'].real.mean())
sb = np.mean([bm(spot, q) for q in ('1Q2026', '2Q2026', '3Q2026')]); fb = np.mean([bm(fut, q) for q in ('1Q2026', '2Q2026', '3Q2026')])
out.append(('ExxonMobil', 'non-US crude', '4Q25 to 1-3Q26', xa, xb, bm(spot, '4Q2025'), sb, bm(fut, '4Q2025'), fb))
t = pd.DataFrame(out, columns=['company', 'series', 'window', 'real_pre', 'real_2026', 'spot_pre', 'spot_2026', 'fut_pre', 'fut_2026'])
t['chg_real'] = t.real_2026 - t.real_pre; t['chg_spot'] = t.spot_2026 - t.spot_pre; t['chg_fut'] = t.fut_2026 - t.fut_pre
t['vs_spot'] = t.chg_real - t.chg_spot; t['vs_fut'] = t.chg_real - t.chg_fut
# share of the spot premium captured: 0% = moved like the future, 100% = moved like spot
t['captured_pct'] = 100 * (t.chg_real - t.chg_fut) / (t.chg_spot - t.chg_fut)
pd.set_option('display.width', 200)
print(t[['company', 'series', 'window', 'real_pre', 'real_2026', 'chg_real', 'chg_spot', 'chg_fut', 'vs_spot', 'vs_fut', 'captured_pct']].round(2).to_string(index=False))
print('\nbenchmarks: 9M25 spot %.2f future %.2f; 9M26 spot %.2f future %.2f; 4Q25 spot %.2f future %.2f; 1-3Q26 spot %.2f future %.2f'
      % (bm(spot, '9M2025'), bm(fut, '9M2025'), bm(spot, '9M2026'), bm(fut, '9M2026'), bm(spot, '4Q2025'), bm(fut, '4Q2025'), sb, fb))
t.round(2).to_csv(os.path.join(HERE, '..', 'results', 'peer_realisations.csv'), index=False)
