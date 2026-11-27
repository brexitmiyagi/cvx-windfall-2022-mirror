# Physical against paper: EIA's Brent spot (Dated Brent, cargoes loading in the next weeks) against
# the front-month Brent future (Seeking Alpha CO1:COM). Normally a dollar or two apart. In 2026?
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '..', 'data')
eia = pd.read_csv(os.path.join(D, 'eia_daily_brent_wti_spot_and_wti_contract4.csv'), parse_dates=['date']).dropna(subset=['brent']).set_index('date').brent
fut_d = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_daily_2026.csv'), parse_dates=['date']).set_index('date').co1_close
fut_m = pd.read_csv(os.path.join(D, 'sa_brent_front_month_futures_monthly.csv')).set_index('month').co1_avg
spot_m = eia.groupby(eia.index.strftime('%Y-%m')).mean()
m = pd.DataFrame({'spot': spot_m, 'future': fut_m}).dropna()
m['spread'] = m.spot - m.future
base = m.loc['2015-01':'2021-12', 'spread']
print('monthly spot minus front-month future, 2015-2021: mean %+.2f, typical range %+.2f to %+.2f (5th-95th percentile)' % (base.mean(), base.quantile(.05), base.quantile(.95)))
for per in ['2022-03', '2022-04', '2022-05', '2022-06', '2022-07']:
    print('  %s: %+.2f' % (per, m.loc[per, 'spread']))
print('2022 widest month: %s %+.2f' % (m.loc['2022'].spread.idxmax() if False else m.loc[m.index.str.startswith('2022')].spread.idxmax(), m.loc[m.index.str.startswith('2022')].spread.max()))
for per in [f'2026-{i:02d}' for i in range(1, 12)]:
    if per in m.index: print('  %s: spot %.2f, future %.2f, spread %+.2f' % (per, m.loc[per, 'spot'], m.loc[per, 'future'], m.loc[per, 'spread']))
m.spread.round(2).rename('spot_minus_future').to_csv(os.path.join(HERE, '..', 'results', 'spot_vs_futures_monthly.csv'), index_label='month')
d = pd.DataFrame({'spot': eia, 'future': fut_d}).dropna()
d['spread'] = d.spot - d.future
d.loc['2026'].round(2).to_csv(os.path.join(HERE, '..', 'results', 'spot_vs_futures_daily_2026.csv'))
w = d.loc['2026']
print('2026 daily: widest %s spot %.2f vs future %.2f, %+.2f; 30 Sep %+.2f; latest %s %+.2f' % (
    w.spread.idxmax().date(), w.loc[w.spread.idxmax(), 'spot'], w.loc[w.spread.idxmax(), 'future'], w.spread.max(),
    w.loc['2026-09-30', 'spread'], w.index[-1].date(), w.spread.iloc[-1]))
print('days in 2026 with spot more than $10 over the future: %d of %d' % ((w.spread > 10).sum(), len(w)))
